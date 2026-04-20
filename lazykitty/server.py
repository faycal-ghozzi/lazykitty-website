from starlette.applications import Starlette
from starlette.routing import Route, WebSocketRoute
from starlette.responses import HTMLResponse
from starlette.websockets import WebSocketDisconnect
import json
import inspect
import os

from .page import find_route
from .renderer import render_page

def _static_version():
    """Compute a short hash from static file mtimes for consistent cache-busting."""
    import hashlib
    pkg = os.path.dirname(__file__)
    static = os.path.join(pkg, "static")
    h = hashlib.md5()
    for root, _, files in os.walk(static):
        for fname in sorted(files):
            try:
                h.update(str(os.path.getmtime(os.path.join(root, fname))).encode())
            except OSError:
                pass
    return h.hexdigest()[:8]

_STATIC_V = _static_version()
from .loader import load_pages
from .state import init_session_state, reset_session_state
from .layouts import css_for_route

def _css_links(route_fn):
    """Return link tags for base.css + optional global/custom + layout/page css if present."""
    import os
    package_dir = os.path.dirname(__file__)
    static_dir = os.path.join(package_dir, "static")
    public_dir = os.path.join(os.getcwd(), "public")
    os.makedirs(public_dir, exist_ok=True)
    names = ["base.css"]

    for extra in ("global.css", "custom.css", "styles.css"):
        if (
            os.path.isfile(os.path.join(static_dir, extra))
            or os.path.isfile(os.path.join(public_dir, extra))
        ):
            names.append(extra)

    route_path = getattr(route_fn, "__route_path__", "/")
    names.extend(css_for_route(
        route_path,
        getattr(route_fn, "__use_layouts__", True),
        getattr(route_fn, "__use_global_layout__", True),
    ))
    names.extend(getattr(route_fn, "__css__", []))

    seen = set()
    hrefs = []
    for name in names:
        if not name:
            continue
        if name.startswith("http://") or name.startswith("https://"):
            href = name
        else:
            normalized = name.lstrip("/")
            href = None

            static_path = os.path.join(static_dir, normalized)
            if os.path.isfile(static_path):
                href = f"/_lk_static/{normalized}?v={_STATIC_V}"

            public_path = os.path.join(public_dir, normalized)
            if href is None and os.path.isfile(public_path):
                href = f"/public/{normalized}?v={_STATIC_V}"

            if href is None:
                continue
        if href in seen:
            continue
        seen.add(href)
        hrefs.append(f'<link rel="stylesheet" href="{href}">')

    return "\n".join(hrefs)


def _favicon_tag():
    """Return a <link rel="icon"> tag. User's public/ favicon takes priority over built-in."""
    public_dir = os.path.join(os.getcwd(), "public")
    for name in ("favicon.ico", "favicon.png", "favicon.svg", "favicon.jpg"):
        if os.path.isfile(os.path.join(public_dir, name)):
            return f'<link rel="icon" href="/public/{name}">'
    return f'<link rel="icon" type="image/svg+xml" href="/_lk_static/favicon.svg?v={_STATIC_V}">'


async def web_ui(request):
    path = request.url.path
    if not path.startswith("/"):
        path = "/" + path
    if path != "/" and path.endswith("/"):
        path = path.rstrip("/")
    route_fn = find_route(path) or find_route("/")

    html = f"""
    <html>
    <head>
    <title></title>
    {_favicon_tag()}
    {_css_links(route_fn)}
    </head>
    <body>
    <div id="app"></div>
    <script src="/_lk_static/morphdom.min.js?v={_STATIC_V}"></script>
    <script src="/_lk_static/components/shared.js?v={_STATIC_V}"></script>
    <script src="/_lk_static/components/text.js?v={_STATIC_V}"></script>
    <script src="/_lk_static/components/forms.js?v={_STATIC_V}"></script>
    <script src="/_lk_static/components/layout.js?v={_STATIC_V}"></script>
    <script src="/_lk_static/components/ui.js?v={_STATIC_V}"></script>
    <script src="/_lk_static/runtime.js?v={_STATIC_V}"></script>
    </body>
    </html>
    """
    return HTMLResponse(html)

async def ws_handler(websocket):
    await websocket.accept()

    token = init_session_state()
    current_route = "/"
    fn = find_route(current_route)
    handlers = {}

    try:
        while True:
            msg = await websocket.receive_text()

            try:
                data = json.loads(msg)
            except Exception:
                continue

            if data.get("type") == "render":
                requested = data.get("route") or "/"

                if not requested.startswith("/"):
                    requested = "/" + requested
                if requested != "/" and requested.endswith("/"):
                    requested = requested.rstrip("/")

                route_fn = find_route(requested) or find_route(requested.rstrip("/"))
                if route_fn:
                    if route_fn is not fn:
                        reset_session_state(token)
                        token = init_session_state()
                        fn = route_fn
                        current_route = getattr(route_fn, "__route_path__", requested)
                else:
                    fn = None
                    current_route = requested

            if "event" in data:
                handler = handlers.get(data["event"])
                if handler:
                    try:
                        if "value" in data:
                            result = handler(data.get("value"))
                        else:
                            result = handler()
                    except TypeError:
                        result = handler()
                    if inspect.iscoroutine(result):
                        await result

            if fn is None:
                tree = {"type": "text", "value": "Page not found"}
            else:
                tree = await render_page(fn, handlers)

            await websocket.send_json({
                "type": "tree",
                "tree": tree
            })

    except WebSocketDisconnect:
        pass
    except Exception as e:
        print("WebSocket error:", e)
    finally:
        reset_session_state(token)



def make_app():
    # Load all pages before any route is used
    load_pages()
    
    from .static import static_files

    return Starlette(
        routes=[
            WebSocketRoute("/_lk_ws", ws_handler),
            *static_files("/_lk_static"),
            Route("/", web_ui),
            Route("/{path:path}", web_ui),
        ]
    )

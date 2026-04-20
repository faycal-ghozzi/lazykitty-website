routes = {}
_route_by_func = {}


def page(func=None, *, title=None, use_layouts=True, use_global_layout=True, css=None):
    """
    Decorator to register a page.
    Flags:
      - use_layouts: apply folder/page layouts
      - use_global_layout: apply root layout
      - css: list/str of stylesheet filenames or URLs to include for this page
    """
    def decorator(fn):
        mod = fn.__module__

        # Build route path from module path (pages.foo.bar -> /foo/bar)
        parts = mod.split(".")
        if parts and parts[0] == "pages":
            segments = parts[1:]
            if segments and segments[-1] == "page":
                segments = segments[:-1]
            if segments:
                route_path = "/" + "/".join(segments)
            else:
                route_path = "/"
        else:
            name = parts[-1]
            route_path = "/" if name == "page" else f"/{name}"

        routes[route_path] = fn
        _route_by_func[fn] = route_path

        fn.__use_layouts__ = use_layouts
        fn.__use_global_layout__ = use_global_layout
        fn.__route_path__ = route_path
        fn.__page_title__ = title
        if css is None:
            fn.__css__ = []
        elif isinstance(css, (list, tuple)):
            fn.__css__ = list(css)
        else:
            fn.__css__ = [css]
        return fn

    if func is None:
        return decorator
    return decorator(func)


def find_route(path):
    return routes.get(path)


def route_for_function(fn):
    return getattr(fn, "__route_path__", None)

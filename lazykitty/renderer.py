import inspect
from .components import get_event_registry
from .state import begin_render
from .layouts import apply_layouts
from .page import route_for_function


async def render_page(page_fn, handlers: dict):
    import lazykitty.components as comp

    comp._reset_for_render()
    root = comp.Root()
    comp._BUILD_STACK.append(root)
    stack = comp._BUILD_STACK

    try:
        begin_render()

        result = page_fn()
        if inspect.iscoroutine(result):
            root = await result
        else:
            root = result

        if stack:
            root = stack[0]

        handlers.clear()
        handlers.update(get_event_registry())

        route_path = route_for_function(page_fn)
        tree = await apply_layouts(
            root.to_dict(),
            route_path,
            use_layouts=getattr(page_fn, "__use_layouts__", True),
            use_global=getattr(page_fn, "__use_global_layout__", True),
        )

        page_title = getattr(page_fn, "__page_title__", None)
        if page_title:
            tree["pageTitle"] = page_title

        return tree

    except Exception as e:
        import traceback as _tb
        print("Render error:", e)
        return {
            "type": "dev_error",
            "message": str(e),
            "traceback": _tb.format_exc(),
        }

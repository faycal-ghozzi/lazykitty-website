import inspect

_GLOBAL_KEY = "__global__"
_scoped_layouts = {}
_global_layout = None


def layout(func=None, *, css=None):
    """
    Decorator to register a layout.
    - layout.py: global layout applied to every page
    - pages/__layout__.py: layout for all routes under "/"
    - pages/<dir>/__layout__.py: layout for that route segment and its children
    - css: list/str of stylesheet filenames or URLs to include when this layout wraps a page
    """
    def decorator(fn):
        mod = fn.__module__

        if css is None:
            fn.__css__ = []
        elif isinstance(css, (list, tuple)):
            fn.__css__ = list(css)
        else:
            fn.__css__ = [css]

        if mod == "layout":
            global _global_layout
            _global_layout = fn
            return fn

        if mod.startswith("pages"):
            parts = mod.split(".")

            if parts[-1] != "__layout__":
                return fn

            segments = parts[1:-1]
            if not segments:
                prefix = "/"
            else:
                prefix = "/" + "/".join(segments)

            _scoped_layouts[prefix] = fn
            return fn

        return fn

    if func is None:
        return decorator
    return decorator(func)


def _prefixes_for(path):
    """
    Given route path '/blog/post', return ['/', '/blog', '/blog/post'].
    """
    if path in (None, ""):
        return []

    segments = [seg for seg in path.split("/") if seg]
    prefixes = ["/"]
    current = ""
    for seg in segments:
        current += "/" + seg
        prefixes.append(current)
    return prefixes


async def _maybe_await(result):
    if inspect.iscoroutine(result):
        return await result
    return result


async def _render_layout(fn, child_tree):
    """
    Run a layout function.
    """
    import lazykitty.components as comp

    comp._BUILD_STACK.clear()
    root = comp.Root()
    comp._BUILD_STACK.append(root)

    res = fn(child_tree)
    res = await _maybe_await(res)

    if comp._BUILD_STACK:
        res = comp._BUILD_STACK[0]

    if hasattr(res, "to_dict"):
        return res.to_dict()
    return res


async def apply_layouts(tree, route_path, *, use_layouts=True, use_global=True):
    """
    Apply global and scoped layouts around the rendered page tree.
    """
    if tree is None:
        return tree

    layouts = []

    if use_global and _global_layout:
        layouts.append(_global_layout)

    if use_layouts:
        for prefix in _prefixes_for(route_path):
            fn = _scoped_layouts.get(prefix)
            if fn:
                layouts.append(fn)

    result = tree
    for fn in layouts:
        result = await _render_layout(fn, result)

    return result


def has_layouts():
    return bool(_global_layout or _scoped_layouts)


def css_for_route(route_path, use_layouts=True, use_global=True):
    """
    Return list of css filenames/URLs contributed by layouts for this route.
    """
    css_files = []

    if use_global and _global_layout and hasattr(_global_layout, "__css__"):
        css_files.extend(_global_layout.__css__)

    if use_layouts:
        for prefix in _prefixes_for(route_path):
            fn = _scoped_layouts.get(prefix)
            if fn and hasattr(fn, "__css__"):
                css_files.extend(fn.__css__)

    return css_files

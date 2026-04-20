_BUILD_STACK = []
_event_registry = {}
_GLOBAL_FONT = None
_COMPONENT_ID = 0


def _reset_for_render():
    """Clear builder state and event registry before each render pass."""
    global _COMPONENT_ID
    _BUILD_STACK.clear()
    _event_registry.clear()
    _COMPONENT_ID = 0


def _next_component_id():
    """Generate a stable id within a render pass."""
    global _COMPONENT_ID
    _COMPONENT_ID += 1
    return _COMPONENT_ID


def _normalize_class_name(class_name):
    if class_name is None:
        return None
    if isinstance(class_name, (list, tuple, set)):
        return " ".join(str(c) for c in class_name if c)
    return str(class_name)


def _with_self_align(style_str, justify_self, align_self):
    """Append justify-self / align-self to a pre-normalized style string."""
    extra = ""
    if justify_self:
        extra += f"justify-self:{justify_self};"
    if align_self:
        extra += f"align-self:{align_self};"
    return (style_str or "") + extra or None


def _normalize_style(style):
    """Convert a style dict or string to a CSS string.

    Examples:
        {"background": "#fff", "border_radius": "8px"}
        -> "background:#fff;border-radius:8px;"
    """
    if not style:
        return None
    if isinstance(style, str):
        s = style.strip()
        return s if s.endswith(";") else s + ";"
    parts = []
    for key, value in style.items():
        css_key = key.replace("_", "-")
        parts.append(f"{css_key}:{value}")
    return ";".join(parts) + ";" if parts else None


def append_to_parent(child):
    """Attach child to current component."""
    if not _BUILD_STACK:
        return
    parent = _BUILD_STACK[-1]
    if not hasattr(parent, "children"):
        parent.children = []
    parent.children.append(child)


class Component:
    """Base class for UI components."""

    def __enter__(self):
        _BUILD_STACK.append(self)
        return self

    def __exit__(self, exc_type, exc, tb):
        if not _BUILD_STACK:
            return

        popped = _BUILD_STACK.pop()
        if _BUILD_STACK:
            append_to_parent(popped)


class Root(Component):
    """Invisible root container."""
    def __init__(self):
        self.children = []

    def to_dict(self):
        return {
            "type": "fragment",
            "globalFont": _GLOBAL_FONT,
            "children": [c.to_dict() for c in self.children],
        }


class Column(Component):
    def __init__(self, gap=20, align="start", span=None, class_name=None, html_id=None, style=None, justify_self=None, align_self=None):
        self.gap = gap
        self.align = align
        self.span = max(1, min(12, int(span))) if span is not None else None
        self.children = []
        self.class_name = _normalize_class_name(class_name)
        self.html_id = html_id
        self.style = _with_self_align(_normalize_style(style), justify_self, align_self)

    def to_dict(self):
        return {
            "type": "column",
            "gap": self.gap,
            "align": self.align,
            "span": self.span,
            "className": self.class_name,
            "htmlId": self.html_id,
            "style": self.style,
            "children": [c.to_dict() for c in self.children],
        }


class Row(Component):
    def __init__(self, gap=20, align="start", justify=None, class_name=None, html_id=None, style=None, justify_self=None, align_self=None):
        self.gap = gap
        self.align = align
        self.justify = justify
        self.children = []
        self.class_name = _normalize_class_name(class_name)
        self.html_id = html_id
        self.style = _with_self_align(_normalize_style(style), justify_self, align_self)

    def to_dict(self):
        return {
            "type": "row",
            "gap": self.gap,
            "align": self.align,
            "justify": self.justify,
            "className": self.class_name,
            "htmlId": self.html_id,
            "style": self.style,
            "children": [c.to_dict() for c in self.children],
        }


class Container(Component):
    """
    Centered content container with optional max width and padding.
    """
    def __init__(self, max_width="1200px", padding=24, class_name=None, html_id=None, style=None, justify_self=None, align_self=None):
        self.max_width = max_width
        self.padding = padding
        self.children = []
        self.class_name = _normalize_class_name(class_name)
        self.html_id = html_id
        self.style = _with_self_align(_normalize_style(style), justify_self, align_self)

    def to_dict(self):
        return {
            "type": "container",
            "maxWidth": self.max_width,
            "padding": self.padding,
            "className": self.class_name,
            "htmlId": self.html_id,
            "style": self.style,
            "children": [c.to_dict() for c in self.children],
        }


class Children(Component):
    """
    Inherit Layout in sub pages.
    """
    def __init__(self, subtree):
        self.subtree = subtree
        append_to_parent(self)

    def to_dict(self):
        return self.subtree


class Text(Component):
    def __init__(
        self,
        value,
        redirect=None,
        font=None,
        align=None,
        class_name=None,
        classes=None,
        html_id=None,
        style=None,
        justify_self=None,
        align_self=None,
    ):
        self.value = value
        self.redirect = redirect
        self.font = font
        self.align = align if align in ("left", "right", "center", "justify") else None
        self.class_name = _normalize_class_name(class_name or classes)
        self.html_id = html_id
        self.style = _with_self_align(_normalize_style(style), justify_self, align_self)
        append_to_parent(self)

    def to_dict(self):
        return {
            "type": "text",
            "value": self.value,
            "redirect": self.redirect,
            "font": self.font,
            "align": self.align,
            "className": self.class_name,
            "htmlId": self.html_id,
            "style": self.style,
        }


class Header(Component):
    def __init__(
        self,
        value,
        level=1,
        font=None,
        align=None,
        class_name=None,
        classes=None,
        html_id=None,
        style=None,
        justify_self=None,
        align_self=None,
    ):
        self.value = value
        self.level = max(1, min(6, int(level or 1)))
        self.font = font
        self.align = align if align in ("left", "right", "center", "justify") else None
        self.class_name = _normalize_class_name(class_name or classes)
        self.html_id = html_id
        self.style = _with_self_align(_normalize_style(style), justify_self, align_self)
        append_to_parent(self)

    def to_dict(self):
        return {
            "type": "header",
            "value": self.value,
            "level": self.level,
            "font": self.font,
            "align": self.align,
            "className": self.class_name,
            "htmlId": self.html_id,
            "style": self.style,
        }


class Button(Component):
    def __init__(self, label, on_click=None, class_name=None, html_id=None, style=None, justify_self=None, align_self=None):
        self.label = label
        self.on_click = on_click
        self.id = _next_component_id()
        self.class_name = _normalize_class_name(class_name)
        self.html_id = html_id
        self.style = _with_self_align(_normalize_style(style), justify_self, align_self)

        if on_click:
            _event_registry[self.id] = on_click

        append_to_parent(self)

    def to_dict(self):
        return {
            "type": "button",
            "label": self.label,
            "id": self.id,
            "className": self.class_name,
            "htmlId": self.html_id,
            "style": self.style,
        }


class Image(Component):
    def __init__(
        self,
        src,
        alt="",
        width=None,
        height=None,
        border_radius="0px",
        object_fit="cover",
        on_click=None,
        class_name=None,
        html_id=None,
        style=None,
        justify_self=None,
        align_self=None,
    ):
        self.src = src
        self.alt = alt
        self.width = width
        self.height = height
        self.border_radius = border_radius
        self.object_fit = object_fit
        self.on_click = on_click
        self.id = _next_component_id()
        self.class_name = _normalize_class_name(class_name)
        self.html_id = html_id
        self.style = _with_self_align(_normalize_style(style), justify_self, align_self)

        if on_click:
            _event_registry[self.id] = on_click

        append_to_parent(self)

    def to_dict(self):
        return {
            "type": "image",
            "src": self.src,
            "alt": self.alt,
            "width": self.width,
            "height": self.height,
            "borderRadius": self.border_radius,
            "objectFit": self.object_fit,
            "id": self.id,
            "className": self.class_name,
            "htmlId": self.html_id,
            "style": self.style,
        }


class Input(Component):
    def __init__(
        self,
        value="",
        placeholder="",
        input_type="text",
        on_change=None,
        class_name=None,
        classes=None,
        html_id=None,
        style=None,
        justify_self=None,
        align_self=None,
    ):
        self.value = value
        self.placeholder = placeholder
        self.input_type = input_type or "text"
        self.on_change = on_change
        self.id = _next_component_id()
        self.class_name = _normalize_class_name(class_name or classes)
        self.html_id = html_id
        self.style = _with_self_align(_normalize_style(style), justify_self, align_self)

        if on_change:
            _event_registry[self.id] = on_change

        append_to_parent(self)

    def to_dict(self):
        return {
            "type": "input",
            "id": self.id,
            "value": self.value,
            "placeholder": self.placeholder,
            "inputType": self.input_type,
            "className": self.class_name,
            "htmlId": self.html_id,
            "style": self.style,
        }


class Checkbox(Component):
    def __init__(
        self,
        label=None,
        checked=False,
        on_change=None,
        class_name=None,
        classes=None,
        html_id=None,
        style=None,
        justify_self=None,
        align_self=None,
    ):
        self.label = label
        self.checked = bool(checked)
        self.on_change = on_change
        self.id = _next_component_id()
        self.class_name = _normalize_class_name(class_name or classes)
        self.html_id = html_id
        self.style = _with_self_align(_normalize_style(style), justify_self, align_self)

        if on_change:
            _event_registry[self.id] = on_change

        append_to_parent(self)

    def to_dict(self):
        return {
            "type": "checkbox",
            "id": self.id,
            "label": self.label,
            "checked": self.checked,
            "className": self.class_name,
            "htmlId": self.html_id,
            "style": self.style,
        }


class RadioGroup(Component):
    def __init__(
        self,
        options,
        selected=None,
        name=None,
        on_change=None,
        class_name=None,
        classes=None,
        html_id=None,
        style=None,
        justify_self=None,
        align_self=None,
    ):
        self.options = self._normalize_options(options)
        self.selected = selected
        self.id = _next_component_id()
        self.name = name or f"rg-{self.id}"
        self.on_change = on_change
        self.class_name = _normalize_class_name(class_name or classes)
        self.html_id = html_id
        self.style = _with_self_align(_normalize_style(style), justify_self, align_self)

        if on_change:
            _event_registry[self.id] = on_change

        append_to_parent(self)

    def _normalize_options(self, options):
        normalized = []
        for opt in options or []:
            if isinstance(opt, dict):
                label = opt.get("label") or opt.get("text") or ""
                value = opt.get("value") if "value" in opt else label
            else:
                label = str(opt)
                value = opt
            normalized.append({"label": label, "value": value})
        return normalized

    def to_dict(self):
        return {
            "type": "radiogroup",
            "id": self.id,
            "options": self.options,
            "selected": self.selected,
            "name": self.name,
            "className": self.class_name,
            "htmlId": self.html_id,
            "style": self.style,
        }


class Select(Component):
    def __init__(
        self,
        options,
        selected=None,
        placeholder=None,
        on_change=None,
        class_name=None,
        classes=None,
        html_id=None,
        style=None,
        justify_self=None,
        align_self=None,
    ):
        self.options = self._normalize_options(options)
        self.selected = selected
        self.placeholder = placeholder
        self.on_change = on_change
        self.id = _next_component_id()
        self.class_name = _normalize_class_name(class_name or classes)
        self.html_id = html_id
        self.style = _with_self_align(_normalize_style(style), justify_self, align_self)

        if on_change:
            _event_registry[self.id] = on_change

        append_to_parent(self)

    def _normalize_options(self, options):
        normalized = []
        for opt in options or []:
            if isinstance(opt, dict):
                label = opt.get("label") or opt.get("text") or ""
                value = opt.get("value") if "value" in opt else label
            else:
                label = str(opt)
                value = opt
            normalized.append({"label": label, "value": value})
        return normalized

    def to_dict(self):
        return {
            "type": "select",
            "id": self.id,
            "options": self.options,
            "selected": self.selected,
            "placeholder": self.placeholder,
            "className": self.class_name,
            "htmlId": self.html_id,
            "style": self.style,
        }


class Table(Component):
    def __init__(
        self,
        columns,
        rows=None,
        actions=None,
        searchable=True,
        sortable=True,
        striped=True,
        rows_per_page=10,
        class_name=None,
        html_id=None,
        style=None,
        justify_self=None,
        align_self=None,
    ):
        self._raw_rows = list(rows or [])
        self.columns = self._normalize_columns(columns)
        self.rows = self._normalize_rows(self._raw_rows, self.columns)
        self.action_rows = self._register_actions(actions or [], self._raw_rows)
        self.searchable = searchable
        self.sortable = sortable
        self.striped = striped
        self.rows_per_page = rows_per_page
        self.table_id = _next_component_id()
        self.class_name = _normalize_class_name(class_name)
        self.html_id = html_id
        self.style = _with_self_align(_normalize_style(style), justify_self, align_self)
        append_to_parent(self)

    def _normalize_columns(self, columns):
        result = []
        for col in columns:
            if isinstance(col, str):
                result.append({"key": col, "label": col})
            elif isinstance(col, dict):
                key = col.get("key") or col.get("label") or ""
                label = col.get("label") or key
                result.append({"key": key, "label": label})
        return result

    def _normalize_rows(self, rows, columns):
        result = []
        for row in rows:
            if isinstance(row, (list, tuple)):
                cells = {col["key"]: (row[i] if i < len(row) else "") for i, col in enumerate(columns)}
                result.append(cells)
            elif isinstance(row, dict):
                result.append({k: str(v) if v is not None else "" for k, v in row.items()})
        return result

    def _register_actions(self, actions, raw_rows):
        """Generate a unique event ID per action×row and register the handler."""
        result = []
        for row in raw_rows:
            row_actions = []
            for action in actions:
                action_id = _next_component_id()
                on_click = action.get("on_click")
                if on_click:
                    _event_registry[action_id] = lambda r=row: on_click(r)
                row_actions.append({
                    "id": action_id,
                    "label": action.get("label", ""),
                    "style": _normalize_style(action.get("style")),
                })
            result.append(row_actions)
        return result

    def to_dict(self):
        return {
            "type": "table",
            "tableId": self.table_id,
            "columns": self.columns,
            "rows": self.rows,
            "actionRows": self.action_rows,
            "searchable": self.searchable,
            "sortable": self.sortable,
            "striped": self.striped,
            "perPage": self.rows_per_page,
            "className": self.class_name,
            "htmlId": self.html_id,
            "style": self.style,
        }


class Divider(Component):
    def __init__(self, color="#e5e7eb", thickness=1, margin=16, class_name=None, html_id=None, style=None, justify_self=None, align_self=None):
        self.color = color
        self.thickness = thickness
        self.margin = margin
        self.class_name = _normalize_class_name(class_name)
        self.html_id = html_id
        self.style = _with_self_align(_normalize_style(style), justify_self, align_self)
        append_to_parent(self)

    def to_dict(self):
        return {
            "type": "divider",
            "color": self.color,
            "thickness": self.thickness,
            "margin": self.margin,
            "className": self.class_name,
            "htmlId": self.html_id,
            "style": self.style,
        }


class Badge(Component):
    def __init__(self, label, color="white", background="#3b82f6", radius="999px", class_name=None, html_id=None, style=None, justify_self=None, align_self=None):
        self.label = label
        self.color = color
        self.background = background
        self.radius = radius
        self.class_name = _normalize_class_name(class_name)
        self.html_id = html_id
        self.style = _with_self_align(_normalize_style(style), justify_self, align_self)
        append_to_parent(self)

    def to_dict(self):
        return {
            "type": "badge",
            "label": self.label,
            "color": self.color,
            "background": self.background,
            "radius": self.radius,
            "className": self.class_name,
            "htmlId": self.html_id,
            "style": self.style,
        }


class Spinner(Component):
    def __init__(self, size=32, color="#3b82f6", thickness=3, class_name=None, html_id=None, style=None, justify_self=None, align_self=None):
        self.size = size
        self.color = color
        self.thickness = thickness
        self.class_name = _normalize_class_name(class_name)
        self.html_id = html_id
        self.style = _with_self_align(_normalize_style(style), justify_self, align_self)
        append_to_parent(self)

    def to_dict(self):
        return {
            "type": "spinner",
            "size": self.size,
            "color": self.color,
            "thickness": self.thickness,
            "className": self.class_name,
            "htmlId": self.html_id,
            "style": self.style,
        }


class Card(Component):
    def __init__(self, padding=24, radius="12px", shadow=True, background="#ffffff", class_name=None, html_id=None, style=None, justify_self=None, align_self=None):
        self.padding = padding
        self.radius = radius
        self.shadow = shadow
        self.background = background
        self.children = []
        self.class_name = _normalize_class_name(class_name)
        self.html_id = html_id
        self.style = _with_self_align(_normalize_style(style), justify_self, align_self)

    def to_dict(self):
        return {
            "type": "card",
            "padding": self.padding,
            "radius": self.radius,
            "shadow": self.shadow,
            "background": self.background,
            "className": self.class_name,
            "htmlId": self.html_id,
            "style": self.style,
            "children": [c.to_dict() for c in self.children],
        }


class Spacer(Component):
    def __init__(self, size=16, horizontal=False, style=None, justify_self=None, align_self=None):
        self.size = size
        self.horizontal = horizontal
        self.style = _with_self_align(_normalize_style(style), justify_self, align_self)
        append_to_parent(self)

    def to_dict(self):
        return {
            "type": "spacer",
            "size": self.size,
            "horizontal": self.horizontal,
            "style": self.style,
        }


def set_global_font(font_family):
    """Set a default font-family applied to the whole page."""
    global _GLOBAL_FONT
    _GLOBAL_FONT = font_family


def get_event_registry():
    return _event_registry

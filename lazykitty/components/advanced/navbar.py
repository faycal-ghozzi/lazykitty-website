from ..base import Component, append_to_parent, _normalize_class_name, _normalize_style


class Navbar(Component):
    """
    Flexible navigation bar with optional logo, simple links, and icon dropdowns.
    - `items`: list of labels or dicts. When labels are strings, `redirects` can map to hrefs.
    - `redirects`: optional list of hrefs aligned with `items` when items are strings.
    - `logo_src`/`logo_redirect`: optional brand image and its click target.
    - `dropdowns`: list of dicts like
        { "icon": "fa fa-shopping-cart", "label": "Cart", "items": [{"label": "View cart", "href": "/cart"}] }
    - `position`: "sticky" or "fixed" to pin the bar; `top` controls offset when pinned.
    - `height`/`background`: optional style overrides (height accepts any CSS length; background expects a color value such as a hex code).
    """
    def __init__(
        self,
        items=None,
        redirects=None,
        logo_src=None,
        logo_alt="",
        logo_redirect=None,
        dropdowns=None,
        position=None,
        top=0,
        height=None,
        background=None,
        class_name=None,
        html_id=None,
        style=None,
    ):
        self.items = self._normalize_items(items or [], redirects or [])
        self.logo = self._normalize_logo(logo_src, logo_alt, logo_redirect)
        self.dropdowns = self._normalize_dropdowns(dropdowns or [])
        self.position = position if position in ("sticky", "fixed") else None
        self.top = 0 if top is None else top
        self.height = height
        self.background = background
        self.class_name = _normalize_class_name(class_name)
        self.html_id = html_id
        self.style = _normalize_style(style)
        append_to_parent(self)

    def _normalize_logo(self, logo_src, logo_alt, logo_redirect):
        if not logo_src:
            return None
        return {
            "src": logo_src,
            "alt": logo_alt or "",
            "redirect": logo_redirect,
        }

    def _normalize_items(self, items, redirects):
        normalized = []
        for idx, item in enumerate(items):
            if isinstance(item, str):
                normalized.append({
                    "label": item,
                    "href": redirects[idx] if idx < len(redirects) else None,
                })
                continue

            if isinstance(item, dict):
                label = item.get("label") or item.get("text")
                href = item.get("href") or item.get("redirect")
                if label:
                    normalized.append({"label": label, "href": href})
                continue

            normalized.append({"label": str(item), "href": redirects[idx] if idx < len(redirects) else None})
        return normalized

    def _normalize_dropdowns(self, dropdowns):
        normalized = []
        for dd in dropdowns:
            if not isinstance(dd, dict):
                continue
            items = []
            for entry in dd.get("items") or []:
                if isinstance(entry, str):
                    items.append({"label": entry, "href": None})
                    continue
                if isinstance(entry, dict):
                    label = entry.get("label") or entry.get("text")
                    href = entry.get("href") or entry.get("redirect")
                    if label:
                        items.append({"label": label, "href": href})
            normalized.append({
                "icon": dd.get("icon"),
                "label": dd.get("label"),
                "items": items,
            })
        return normalized

    def to_dict(self):
        return {
            "type": "navbar",
            "logo": self.logo,
            "items": self.items,
            "dropdowns": self.dropdowns,
            "position": self.position,
            "top": self.top,
            "height": self.height,
            "background": self.background,
            "className": self.class_name,
            "htmlId": self.html_id,
            "style": self.style,
        }

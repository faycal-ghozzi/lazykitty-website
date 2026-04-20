from lazykitty import (
    page, state,
    Column, Row, Container, Card,
    Text, Header, Button, Image, Badge, Spacer, Divider, Input,
)

T = {
    "en": {
        "badge": "Coming Soon",
        "headline": "Build UIs in Pure Python",
        "tagline": (
            "LazyKitty is a reactive Python web framework. "
            "Write functions, get a live UI, no JavaScript required."
        ),
        "notify_btn": "Notify Me",
        "notify_placeholder": "your@email.com",
        "preview_title": "As simple as this",
        "f1_title": "Pure Python",
        "f1_desc": "No JavaScript, no templates, no config files. Just Python functions that describe your UI.",
        "f2_title": "Real-time",
        "f2_desc": "WebSocket-powered reactivity. State changes update the UI instantly, no full reload.",
        "f3_title": "Zero Setup",
        "f3_desc": "One command to scaffold a project. One more to run it. Live in under a minute.",
        "toggle_dark": "Dark",
        "toggle_light": "Light",
        "footer": "© 2025 LazyKitty · lazykitty.dev",
    },
    "fr": {
        "badge": "Bientôt disponible",
        "headline": "Créez des UIs en Python pur",
        "tagline": (
            "LazyKitty est un framework web Python réactif. "
            "Écrivez des fonctions, obtenez une UI en direct, sans JavaScript."
        ),
        "notify_btn": "Me notifier",
        "notify_placeholder": "votre@email.com",
        "preview_title": "Aussi simple que ça",
        "f1_title": "Python pur",
        "f1_desc": "Pas de JavaScript, pas de templates, pas de config. Juste des fonctions Python.",
        "f2_title": "Temps réel",
        "f2_desc": "Réactivité WebSocket. Les changements d'état mettent à jour l'UI instantanément.",
        "f3_title": "Zéro config",
        "f3_desc": "Une commande pour démarrer. Une pour lancer. En ligne en moins d'une minute.",
        "toggle_dark": "Sombre",
        "toggle_light": "Clair",
        "footer": "© 2025 LazyKitty · lazykitty.dev",
    },
}

CODE_LINES = [
    "from lazykitty import page, state, Column, Header, Button, Text",
    "",
    "@page",
    "def home():",
    "    counter = state(0)",
    "",
    "    with Column(gap=16):",
    "        Header('My App', level=1)",
    "        Text(f'Clicked {counter()} times')",
    "        Button('Increment', on_click=lambda: counter(counter() + 1))",
]


@page(title="LazyKitty — Coming Soon", use_global_layout=False, use_layouts=False)
def home():
    dark = state(False)
    lang = state("en")
    email = state("")

    t = T[lang()]

    #  Color tokens 
    if dark():
        bg          = "#0f172a"
        card_bg     = "#1e293b"
        text_main   = "#f1f5f9"
        text_sub    = "#94a3b8"
        border      = "#334155"
        code_bg     = "#020817"
        logo_filter = "brightness(0) invert(1)"
        btn_ghost   = {"background": "transparent", "color": text_main, "border": "1px solid #334155", "padding": "6px 14px", "font_size": "0.85rem"}
    else:
        bg          = "#ffffff"
        card_bg     = "#f8fafc"
        text_main   = "#0f172a"
        text_sub    = "#64748b"
        border      = "#e2e8f0"
        code_bg     = "#1e293b"
        logo_filter = "none"
        btn_ghost   = {"background": "transparent", "color": text_main, "border": "1px solid #e2e8f0", "padding": "6px 14px", "font_size": "0.85rem"}

    accent = "#6366f1"

    #  Full-page wrapper
    with Column(gap=0, style={"background": bg, "min_height": "100vh", "width": "100%"}):

        # Nav
        with Row(
            justify="between",
            align="center",
            style={
                "padding": "14px 40px",
                "border_bottom": f"1px solid {border}",
                "background": bg,
                "position": "sticky",
                "top": "0",
                "z_index": "100",
            },
        ):
            Image(src="/public/thumbnail.png", alt="LazyKitty", height="32px", style={"filter": logo_filter})
            with Row(gap=8, align="center"):
                Button(
                    "FR" if lang() == "en" else "EN",
                    on_click=lambda: lang("fr" if lang() == "en" else "en"),
                    style=btn_ghost,
                )
                Button(
                    t["toggle_dark"] if not dark() else t["toggle_light"],
                    on_click=lambda: dark(not dark()),
                    style=btn_ghost,
                )

        # Body
        with Column(gap=72, align="center", style={"padding": "56px 64px 100px", "width": "100%"}):

            #  Hero 
            with Column(gap=24, align="center"):
                Image(
                    src="/public/logo.png",
                    alt="LazyKitty",
                    height="200px",
                    style={"filter": logo_filter},
                )
                Badge(t["badge"], background=accent, color="#ffffff", radius="999px")
                Header(
                    t["headline"],
                    level=1,
                    align="center",
                    style={
                        "color": text_main,
                        "font_size": "clamp(2rem, 5vw, 3.25rem)",
                        "font_weight": "800",
                        "line_height": "1.15",
                        "letter_spacing": "-0.02em",
                    },
                )
                Text(
                    t["tagline"],
                    align="center",
                    style={
                        "color": text_sub,
                        "max_width": "560px",
                        "font_size": "1.1rem",
                        "line_height": "1.75",
                    },
                )
                Spacer(4)
                # with Row(gap=8, align="center", justify="center"):
                #     Input(
                #         value=email(),
                #         placeholder=t["notify_placeholder"],
                #         on_change=lambda v: email(v),
                #         style={
                #             "width": "240px",
                #             "padding": "10px 16px",
                #             "border": f"1px solid {border}",
                #             "border_radius": "8px",
                #             "background": card_bg,
                #             "color": text_main,
                #             "font_size": "0.95rem",
                #         },
                #     )
                #     Button(
                #         t["notify_btn"],
                #         style={
                #             "background": accent,
                #             "color": "#ffffff",
                #             "padding": "10px 22px",
                #             "font_weight": "600",
                #             "font_size": "0.95rem",
                #         },
                #     )

            #  Code preview 
            with Column(gap=14, align="start", style={"width": "100%"}):
                Header(t["preview_title"], level=3, style={"color": text_main})
                with Card(
                    padding=0,
                    background=code_bg,
                    style={
                        "border": "none",
                        "border_radius": "12px",
                        "overflow": "hidden",
                        "width": "100%",
                    },
                ):
                    # Window chrome
                    # with Row(
                    #     gap=6,
                    #     align="center",
                    #     style={"padding": "12px 16px", "border_bottom": "1px solid #ffffff15"},
                    # ):
                    #     Badge("", background="#ef4444", radius="50%", style={"width": "20px", "height": "20px", "min_width": "12px"})
                    #     Badge("", background="#f59e0b", radius="50%", style={"width": "20px", "height": "20px", "min_width": "12px"})
                    #     Badge("", background="#22c55e", radius="50%", style={"width": "20px", "height": "20px", "min_width": "12px"})
                    # Code lines
                    with Column(gap=0, style={"padding": "20px 28px"}):
                        for line in CODE_LINES:
                            Text(
                                line if line else " ",
                                font="'Fira Code', 'Cascadia Code', 'Courier New', monospace",
                                style={
                                    "color": "#e2e8f0",
                                    "font_size": "0.875rem",
                                    "line_height": "1.75",
                                    "white_space": "pre",
                                },
                            )

            #  Feature cards
            with Row(gap=20):
                for title, desc in [
                    (t["f1_title"], t["f1_desc"]),
                    (t["f2_title"], t["f2_desc"]),
                    (t["f3_title"], t["f3_desc"]),
                ]:
                    with Column(span=4):
                        with Card(
                            background=card_bg,
                            style={"border": f"1px solid {border}", "height": "100%"},
                        ):
                            with Column(gap=10):
                                Header(title, level=4, style={"color": text_main})
                                Text(desc, style={"color": text_sub, "line_height": "1.65", "font_size": "0.95rem"})

            #  Footer 
            with Column(gap=20, align="center", style={"width": "100%"}):
                Divider(style={"border_color": border})
                Text(t["footer"], align="center", style={"color": text_sub, "font_size": "0.85rem"})

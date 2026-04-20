from lazykitty import layout, Column, Children, Navbar


@layout(css="layout.css")
def root_layout(children):
    with Column(gap=24, align="start"):
        Navbar(
            items=["Home"],
            redirects=["/"],
            height="64px",
            background="#ffffff",
            position="sticky",
            top=0,
        )

        Children(children)

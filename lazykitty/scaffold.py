import os
import shutil
from textwrap import dedent

_INIT_PY = "__init__.py"


def _is_installed():
    """Return True when lazykitty is available as an installed package
    (regular pip install OR editable pip install -e).
    Returns False when running directly from a cloned source tree with no install.
    """
    try:
        import importlib.metadata
        importlib.metadata.distribution("lazykitty")
        return True
    except importlib.metadata.PackageNotFoundError:
        return False


def _ask_db_choice():
    print("Choose database type:")
    print("  [1] SQL")
    print("  [2] NoSQL")
    print("  [3] No database")
    choice = input("> ").strip()
    mapping = {
        "1": "sql",
        "2": "nosql",
        "3": "none",
        "sql": "sql",
        "nosql": "nosql",
        "none": "none",
        "no": "none",
    }
    return mapping.get(choice.lower(), "none")


def _copy_framework(target_root: str):
    """
    Copy the current lazykitty framework package into the new project so it is self-contained.
    """
    here = os.path.dirname(os.path.dirname(__file__))  # repo/project root containing lazykitty
    src = os.path.join(here, "lazykitty")
    dst = os.path.join(target_root, "lazykitty")

    if not os.path.isdir(src):
        raise RuntimeError("Could not locate 'lazykitty' source package to copy.")

    def _ignore(path, names):
        ignored = []
        for name in names:
            if name in {"__pycache__", ".pytest_cache", ".git"}:
                ignored.append(name)
        return ignored

    shutil.copytree(src, dst, ignore=_ignore)


def create_project(name: str):
    """
    Scaffold a new LazyKitty project in a folder named `name`.
    The project will contain:
      - main.py           (dev entrypoint)
      - layout.py         (global layout)
      - pages/            (with a sample page)
      - app/models.py, app/services.py
      - public/
      - requirements.txt  (when lazykitty is installed as a package)
      - lazykitty/        (framework copy — only when running from uninstalled source)
      - lazycat.json      (records database selection)
    """
    target_root = os.path.abspath(name)
    if os.path.exists(target_root):
        raise SystemExit(f"Target folder '{target_root}' already exists.")

    os.makedirs(target_root, exist_ok=True)

    print(f"Creating LazyKitty project in: {target_root}")
    db_choice = _ask_db_choice()
    print(f"Using database: {db_choice}")

    installed = _is_installed()
    if installed:
        # Clean install — framework comes from site-packages, no copy needed.
        from . import __version__
        with open(os.path.join(target_root, "requirements.txt"), "w", encoding="utf-8") as f:
            f.write(f"lazykitty>={__version__}\n")
    else:
        # Running from uninstalled source — embed a copy so the project is self-contained.
        _copy_framework(target_root)

    # Basic tree
    pages_dir = os.path.join(target_root, "pages")
    app_dir = os.path.join(target_root, "app")
    public_dir = os.path.join(target_root, "public")
    migrations_dir = os.path.join(target_root, "migrations")
    os.makedirs(pages_dir, exist_ok=True)
    os.makedirs(app_dir, exist_ok=True)
    os.makedirs(public_dir, exist_ok=True)
    os.makedirs(migrations_dir, exist_ok=True)

    # main.py
    with open(os.path.join(target_root, "main.py"), "w", encoding="utf-8") as f:
        f.write(
            dedent(
                """\
                from lazykitty.server import make_app
                import uvicorn


                app = make_app()


                if __name__ == "__main__":
                    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
                """
            )
        )

    # global layout.py
    with open(os.path.join(target_root, "layout.py"), "w", encoding="utf-8") as f:
        f.write(
            dedent(
                """\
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
                """
            )
        )

    # pages/__init__.py
    with open(os.path.join(pages_dir, _INIT_PY), "w", encoding="utf-8") as f:
        f.write("")

    # pages/page.py (home)
    if db_choice == "sql":
        home_content = dedent(
            """\
            from lazykitty import (
                page, state, run_db,
                Container, Column, Row, Card,
                Header, Text, Button, Input, Divider, Spacer,
            )
            from app.services import get_all_users, create_user, delete_user


            @page
            async def home():
                users  = state([])
                name   = state("")
                email  = state("")
                loaded = state(False)
                error  = state("")

                async def load():
                    users(await run_db(get_all_users))

                # Load once per session — state persists between renders
                if not loaded():
                    loaded(True)
                    await load()

                async def handle_create():
                    if not name().strip() or not email().strip():
                        error("Name and email are required.")
                        return
                    error("")
                    await run_db(create_user, name().strip(), email().strip())
                    name("")
                    email("")
                    await load()

                async def handle_delete(uid):
                    await run_db(delete_user, uid)
                    await load()

                with Container(max_width="800px"):
                    with Column(gap=24):
                        Header("Users", level=1)

                        with Card():
                            with Column(gap=12):
                                Header("Add User", level=4)
                                Input(
                                    value=name(),
                                    placeholder="Full name",
                                    on_change=lambda v: name(v),
                                )
                                Input(
                                    value=email(),
                                    placeholder="Email address",
                                    input_type="email",
                                    on_change=lambda v: email(v),
                                )
                                if error():
                                    Text(error(), style={"color": "#ef4444"})
                                Button("Add User", on_click=handle_create)

                        Divider()

                        if not users():
                            Text(
                                "No users yet. Add one above.",
                                style={"color": "#9ca3af"},
                            )
                        else:
                            with Column(gap=12):
                                for u in users():
                                    with Card(
                                        shadow=False,
                                        style={"border": "1px solid #e5e7eb"},
                                    ):
                                        with Row(gap=16, align="center"):
                                            with Column(span=9):
                                                Text(f"*{u['name']}*")
                                                Text(
                                                    u["email"],
                                                    style={
                                                        "color": "#6b7280",
                                                        "font_size": "0.9rem",
                                                    },
                                                )
                                            with Column(span=3):
                                                Button(
                                                    "Delete",
                                                    on_click=lambda uid=u["id"]: handle_delete(uid),
                                                    style={
                                                        "background": "#ef4444",
                                                        "padding": "6px 14px",
                                                    },
                                                )
            """
        )
    else:
        home_content = dedent(
            """\
            from lazykitty import page, state, Column, Container, Text, Header, Button


            @page
            def home():
                counter = state(0)

                with Container(max_width="960px"):
                    with Column(gap=16, align="start"):
                        Header("Welcome to *LazyCat*", level=1)
                        Text(
                            "Edit pages/page.py to get started.\\n"
                            "Use *bold*, \\\\italic\\\\, and _underline_.",
                            align="left",
                        )
                        Text(f"Counter: *{counter()}*")
                        Button("Increment", on_click=lambda: counter(counter() + 1))
            """
        )
    with open(os.path.join(pages_dir, "page.py"), "w", encoding="utf-8") as f:
        f.write(home_content)

    # app/__init__.py
    with open(os.path.join(app_dir, _INIT_PY), "w", encoding="utf-8") as f:
        f.write("")

    # app/models.py
    if db_choice == "sql":
        models_content = dedent(
            """\
            from dataclasses import dataclass


            @dataclass
            class User:
                id: int
                name: str
                email: str

                @staticmethod
                def from_row(row: dict) -> "User":
                    return User(id=row["id"], name=row["name"], email=row["email"])
            """
        )
    else:
        models_content = dedent(
            """\
            \"\"\"Place your data models here.\"\"\"
            from dataclasses import dataclass


            @dataclass
            class User:
                id: int
                name: str
                email: str
            """
        )
    with open(os.path.join(app_dir, "models.py"), "w", encoding="utf-8") as f:
        f.write(models_content)

    # app/services.py
    if db_choice == "sql":
        services_content = dedent(
            """\
            \"\"\"
            Database service functions for the users table.

            All functions here are plain synchronous Python.
            Call them from async page handlers using run_db():

                users = await run_db(get_all_users)
                await run_db(create_user, name, email)
                await run_db(delete_user, user_id)
            \"\"\"
            from typing import List, Dict
            from lazykitty.db import get_connection


            def get_all_users() -> List[Dict]:
                conn = get_connection()
                try:
                    rows = conn.execute(
                        "SELECT id, name, email FROM users ORDER BY id DESC"
                    ).fetchall()
                    return [{"id": r[0], "name": r[1], "email": r[2]} for r in rows]
                finally:
                    conn.close()


            def create_user(name: str, email: str) -> int:
                conn = get_connection()
                try:
                    cur = conn.execute(
                        "INSERT INTO users (name, email) VALUES (?, ?)", (name, email)
                    )
                    conn.commit()
                    return cur.lastrowid
                finally:
                    conn.close()


            def update_user(user_id: int, name: str, email: str) -> None:
                conn = get_connection()
                try:
                    conn.execute(
                        "UPDATE users SET name = ?, email = ? WHERE id = ?",
                        (name, email, user_id),
                    )
                    conn.commit()
                finally:
                    conn.close()


            def delete_user(user_id: int) -> None:
                conn = get_connection()
                try:
                    conn.execute("DELETE FROM users WHERE id = ?", (user_id,))
                    conn.commit()
                finally:
                    conn.close()
            """
        )
    else:
        services_content = dedent(
            """\
            \"\"\"Place your business logic / services here.

            Pages and event handlers can call functions here to keep UI code clean.
            \"\"\"
            """
        )
    with open(os.path.join(app_dir, "services.py"), "w", encoding="utf-8") as f:
        f.write(services_content)

    # migrations package
    with open(os.path.join(migrations_dir, _INIT_PY), "w", encoding="utf-8") as f:
        f.write("")

    # initial SQL migration for users table (if using SQL)
    if db_choice == "sql":
        with open(
            os.path.join(migrations_dir, "0001_create_users.py"),
            "w",
            encoding="utf-8",
        ) as f:
            f.write(
                dedent(
                    """\
                    def upgrade(conn):
                        conn.execute(
                            \"\"\"
                            CREATE TABLE IF NOT EXISTS users (
                                id INTEGER PRIMARY KEY AUTOINCREMENT,
                                email TEXT UNIQUE NOT NULL,
                                name TEXT NOT NULL
                            );
                            \"\"\"
                        )


                    def downgrade(conn):
                        conn.execute("DROP TABLE IF EXISTS users;")
                    """
                )
            )

    # lazycat.json with DB choice
    with open(os.path.join(target_root, "lazycat.json"), "w", encoding="utf-8") as f:
        f.write(f'{{"database": "{db_choice}"}}\\n')

    print("Project created.")
    print()
    print("Next steps:")
    print(f"  cd {name}")
    if installed:
        print("  pip install -r requirements.txt")
    print("  lazykitty run")
    if db_choice == "sql":
        print("  lazykitty migrations apply")

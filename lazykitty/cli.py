import argparse
import os
import sys
from typing import Optional


def _ensure_project_root():
    """
    Ensure the current working directory is treated as the project root.
    If needed, add it to sys.path so imports like `layout` and `pages.*` resolve.
    """
    cwd = os.getcwd()
    if cwd not in sys.path:
        sys.path.insert(0, cwd)


def _find_free_port(host: str, start: int) -> int:
    import socket
    port = start
    while port < 65535:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            try:
                s.bind((host, port))
                return port
            except OSError:
                port += 1
    raise RuntimeError("No free port found.")


def _cmd_run(args):
    """
    Run the LazyCat dev server for the current project.
    Expects a LazyKitty-style project with `lazykitty/` package present.
    """
    _ensure_project_root()
    import uvicorn

    port = _find_free_port(args.host, args.port)
    if port != args.port:
        print(f"Port {args.port} in use, switching to {port}.")

    uvicorn.run(
        "lazykitty.server:make_app",
        host=args.host,
        port=port,
        reload=True,
        factory=True,
    )


def _cmd_create(args):
    """
    Scaffold a new LazyCat project.
    """
    from .scaffold import create_project
    create_project(args.name)


def _cmd_migrate(args):
    """
    Apply database migrations for the current project.
    """
    _ensure_project_root()
    from lazykitty.db import apply_migrations

    apply_migrations()


def _migrations_apply(args):
    _cmd_migrate(args)


def _migrations_show(args):
    _ensure_project_root()
    from lazykitty.db import list_migrations

    rows = list_migrations()
    if not rows:
        print("No migrations found.")
        return
    for row in rows:
        status = "Y" if row["applied"] else "N"
        ts = row["applied_at"] or "-"
        print(f"{status}  {row['name']}  {ts}")


def _migrations_revert(args):
    _ensure_project_root()
    from lazykitty.db import revert_last, revert_to

    if args.id:
        revert_to(args.id)
    else:
        revert_last()


def _migrations_make(args):
    _ensure_project_root()
    from lazykitty.db import create_migration

    create_migration(args.name)


def main(argv: Optional[list[str]] = None):
    parser = argparse.ArgumentParser(prog="lazykitty")
    sub = parser.add_subparsers(dest="command", required=True)

    # lazykitty run
    run_p = sub.add_parser("run", help="Run LazyKitty dev server in current project")
    run_p.add_argument("--host", default="127.0.0.1")
    run_p.add_argument("--port", type=int, default=8000)
    run_p.set_defaults(func=_cmd_run)

    # lazykitty create <name>
    create_p = sub.add_parser("create", help="Create a new LazyKitty project")
    create_p.add_argument("name", help="Project name / folder to create")
    create_p.set_defaults(func=_cmd_create)

    # lazykitty migrate (alias)
    migrate_p = sub.add_parser("migrate", help="Apply database migrations (alias for 'migrations apply')")
    migrate_p.set_defaults(func=_cmd_migrate)

    # lazykitty migrations ...
    migrations_p = sub.add_parser("migrations", help="Manage database migrations")
    mig_sub = migrations_p.add_subparsers(dest="migrations_command")

    mig_apply = mig_sub.add_parser("apply", help="Apply all pending migrations")
    mig_apply.set_defaults(func=_migrations_apply)

    mig_show = mig_sub.add_parser("show", help="Show migration list and status")
    mig_show.set_defaults(func=_migrations_show)

    mig_revert = mig_sub.add_parser("revert", help="Revert migrations")
    mig_revert.add_argument("id", nargs="?", help="Optional migration name/id to revert down to")
    mig_revert.set_defaults(func=_migrations_revert)

    mig_make = mig_sub.add_parser("migrate", help="Create a new migration file")
    mig_make.add_argument("name", nargs="?", help="Optional description, e.g. 'create users table'")
    mig_make.set_defaults(func=_migrations_make)

    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()

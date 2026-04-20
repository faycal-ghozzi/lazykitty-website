import asyncio
import os
import sqlite3
import sys
from datetime import datetime
from importlib import import_module
from typing import Any, Callable, List, Tuple, Dict, Optional


def _project_root() -> str:
    """
    Return the project root — the working directory where `lazykitty run` is executed.
    Using cwd works for both editable installs and site-packages installs.
    """
    return os.getcwd()


def _ensure_sys_path():
    root = _project_root()
    if root not in sys.path:
        sys.path.insert(0, root)


def _db_path() -> str:
    """
    Resolve the SQLite database path.
    For now this always points to 'lazykitty.sqlite3' in the project root.
    """
    root = _project_root()
    return os.path.join(root, "lazykitty.sqlite3")


async def run_db(fn: Callable, *args: Any, **kwargs: Any) -> Any:
    """
    Run a synchronous database function in a thread pool so it doesn't
    block the async event loop.

    Write all DB logic as plain synchronous functions in app/services.py,
    then call them from async page handlers using run_db:

        users = await run_db(get_all_users)
        await run_db(create_user, name, email)
        await run_db(delete_user, user_id)
    """
    return await asyncio.to_thread(fn, *args, **kwargs)


def get_connection() -> sqlite3.Connection:
    """
    Open a SQLite connection for the current project.
    """
    path = _db_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    conn = sqlite3.connect(path)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def _ensure_migrations_table(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS lazykitty_migrations (
            name TEXT PRIMARY KEY,
            applied_at TEXT NOT NULL
        );
        """
    )
    conn.commit()


def _migrations_dir() -> str:
    return os.path.join(_project_root(), "migrations")


def _list_migration_files() -> List[Tuple[str, str]]:
    """
    Return a list of (name, filename) for migration modules under migrations/.
    Name is the module name without .py, filename is the absolute path.
    """
    mig_dir = _migrations_dir()
    if not os.path.isdir(mig_dir):
        return []

    entries = []
    for entry in os.listdir(mig_dir):
        if not entry.endswith(".py"):
            continue
        if entry.startswith("__"):
            continue
        name = entry[:-3]
        entries.append((name, os.path.join(mig_dir, entry)))

    entries.sort(key=lambda pair: pair[0])
    return entries


def _applied_migrations(conn: sqlite3.Connection) -> List[str]:
    cur = conn.execute("SELECT name FROM lazykitty_migrations ORDER BY applied_at, name;")
    rows = cur.fetchall()
    return [row[0] for row in rows]


def apply_migrations() -> None:
    """
    Apply all pending migrations in the project's migrations/ folder.
    Each migration is a Python module with an `upgrade(conn)` function.
    """
    _ensure_sys_path()
    mig_dir = _migrations_dir()

    if not os.path.isdir(mig_dir):
        print("No migrations/ directory found; nothing to do.")
        return

    conn = get_connection()
    try:
        _ensure_migrations_table(conn)
        applied = set(_applied_migrations(conn))

        files = _list_migration_files()
        if not files:
            print("No migration files found in migrations/.")
            return

        for name, _ in files:
            if name in applied:
                continue

            module_name = f"migrations.{name}"
            print(f"Applying migration {name}...")
            module = import_module(module_name)
            if not hasattr(module, "upgrade"):
                raise RuntimeError(f"Migration {name} has no 'upgrade(conn)' function.")

            module.upgrade(conn)
            conn.execute(
                "INSERT INTO lazykitty_migrations (name, applied_at) VALUES (?, ?);",
                (name, datetime.utcnow().isoformat() + "Z"),
            )
            conn.commit()

        print("Migrations up to date.")
    finally:
        conn.close()


def list_migrations() -> List[Dict[str, Optional[str]]]:
    """
    Return a list of migrations with their applied status:
    [{ "name": str, "applied": bool, "applied_at": str|None }, ...]
    """
    _ensure_sys_path()
    mig_dir = _migrations_dir()
    conn = get_connection()
    try:
        _ensure_migrations_table(conn)
        applied_rows = conn.execute(
            "SELECT name, applied_at FROM lazykitty_migrations ORDER BY applied_at, name;"
        ).fetchall()
        applied_map = {row[0]: row[1] for row in applied_rows}

        files = _list_migration_files()
        result: List[Dict[str, Optional[str]]] = []
        for name, _ in files:
            result.append(
                {
                    "name": name,
                    "applied": name in applied_map,
                    "applied_at": applied_map.get(name),
                }
            )
        return result
    finally:
        conn.close()


def _run_downgrade(conn: sqlite3.Connection, name: str) -> None:
    module_name = f"migrations.{name}"
    module = import_module(module_name)
    if not hasattr(module, "downgrade"):
        raise RuntimeError(f"Migration {name} has no 'downgrade(conn)' function.")
    print(f"Reverting migration {name}...")
    module.downgrade(conn)
    conn.execute("DELETE FROM lazykitty_migrations WHERE name = ?;", (name,))
    conn.commit()


def revert_last() -> None:
    """
    Revert the most recently applied migration (single step).
    """
    _ensure_sys_path()
    conn = get_connection()
    try:
        _ensure_migrations_table(conn)
        row = conn.execute(
            "SELECT name FROM lazykitty_migrations ORDER BY applied_at DESC, name DESC LIMIT 1;"
        ).fetchone()
        if not row:
            print("No applied migrations to revert.")
            return
        name = row[0]
        _run_downgrade(conn, name)
    finally:
        conn.close()


def revert_to(target_name: str) -> None:
    """
    Revert all applied migrations down to and including `target_name`.
    """
    _ensure_sys_path()
    conn = get_connection()
    try:
        _ensure_migrations_table(conn)
        rows = conn.execute(
            "SELECT name FROM lazykitty_migrations ORDER BY applied_at DESC, name DESC;"
        ).fetchall()
        applied = [row[0] for row in rows]
        if target_name not in applied:
            print(f"Migration '{target_name}' not found among applied migrations.")
            return

        for name in applied:
            _run_downgrade(conn, name)
            if name == target_name:
                break
    finally:
        conn.close()


def create_migration(description: Optional[str] = None) -> str:
    """
    Create a new empty migration file in migrations/ and return its name (without .py).
    The name is timestamp-based, similar to Laravel, e.g.:
        20241214182300_create_users_table
    """
    mig_dir = _migrations_dir()
    os.makedirs(mig_dir, exist_ok=True)

    timestamp = datetime.utcnow().strftime("%Y%m%d%H%M%S")
    if description:
        slug = (
            description.strip()
            .lower()
            .replace(" ", "_")
            .replace("-", "_")
        )
    else:
        slug = "migration"

    base_name = f"{timestamp}_{slug}"
    filename = base_name + ".py"
    path = os.path.join(mig_dir, filename)

    if os.path.exists(path):
        raise SystemExit(f"Migration file already exists: {filename}")

    template = '''def upgrade(conn):
    """
    Apply this migration.
    Use `conn.execute("SQL")` calls here.
    """
    pass


def downgrade(conn):
    """
    Reverse this migration.
    """
    pass
'''
    with open(path, "w", encoding="utf-8") as f:
        f.write(template)

    print(f"Created migration {filename}")
    return base_name

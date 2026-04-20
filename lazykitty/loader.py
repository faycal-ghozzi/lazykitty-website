import importlib
import os
import sys

def load_pages():
    # project root is wherever the user runs `lazykitty run` from
    project_root = os.getcwd()
    pages_dir = os.path.join(project_root, "pages")

    if project_root not in sys.path:
        sys.path.append(project_root)

    # Load global layout (if 'layout.py' present)
    global_layout_path = os.path.join(project_root, "layout.py")
    if os.path.isfile(global_layout_path):
        importlib.import_module("layout")

    for root, dirs, files in os.walk(pages_dir):
        for file in files:
            if not file.endswith(".py"):
                continue

            # Allow __layout__.py but skip other dunder files like __init__.py
            if file.startswith("__") and file != "__layout__.py":
                continue

            # Convert path to dotted module
            full_path = os.path.join(root, file)
            rel_path = os.path.relpath(full_path, project_root)
            module = rel_path[:-3].replace(os.sep, ".")

            importlib.import_module(module)

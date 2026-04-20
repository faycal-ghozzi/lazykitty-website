from starlette.staticfiles import StaticFiles
from starlette.routing import Mount
import os

def static_files(url_prefix="/_lk_static"):
    """
    Returns a list containing starlette mounts to serve the LazyKitty static assets and
    a project-level public folder for user-provided assets (images/css/js).
    """
    package_dir = os.path.dirname(__file__)
    static_dir = os.path.join(package_dir, "static")

    public_dir = os.path.join(os.getcwd(), "public")
    os.makedirs(public_dir, exist_ok=True)

    return [
        Mount(
            url_prefix,
            app=StaticFiles(directory=static_dir),
            name="lazykitty-static"
        ),
        Mount(
            "/public",
            app=StaticFiles(directory=public_dir),
            name="lazykitty-public"
        ),
    ]

"""Serves the built React frontend."""
from flask import Blueprint, current_app, send_from_directory

pages = Blueprint("pages", __name__)


# Every page uses the same HTML file. React Router reads the address and
# shows the right page. Keep this list the same as in frontend/src/App.jsx.
@pages.get("/")
@pages.get("/detect")
@pages.get("/history")
@pages.get("/dashboard")
@pages.get("/library")
@pages.get("/library/<_disease_id>")
@pages.get("/about")
def react_app(_disease_id=None):
    dist = current_app.config["FRONTEND_DIST"]
    if not (dist / "index.html").is_file():
        return "The frontend is not built. Run 'npm install' and 'npm run build' in the frontend folder.", 503
    return send_from_directory(dist, "index.html")


@pages.get("/favicon.svg")
def favicon():
    return send_from_directory(current_app.config["FRONTEND_DIST"], "favicon.svg")


@pages.get("/uploads/<filename>")
def uploaded_image(filename):
    return send_from_directory(current_app.config["UPLOAD_DIR"], filename)


@pages.get("/assets/<path:filename>")
def assets(filename):
    # send_from_directory blocks paths such as ../../secret.
    return send_from_directory(current_app.config["FRONTEND_DIST"] / "assets", filename)

"""Creates the Flask application."""
import mimetypes

from flask import Flask

from app import database
from app.responses import register_error_handlers
from app.routes.diseases import diseases
from app.routes.history import history
from app.routes.pages import pages
from app.routes.prediction import prediction
from config import Config

# Some Windows computers report .js files as plain text, and browsers then
# refuse to run them. Setting the type here avoids a blank page.
mimetypes.add_type("text/javascript", ".js")


def create_app(config=Config):
    # static_folder=None because routes/pages.py serves the built React files.
    app = Flask(__name__, static_folder=None)
    app.config.from_object(config)

    database.init_app(app)

    # Each blueprint is a group of related addresses.
    app.register_blueprint(prediction, url_prefix="/api")
    app.register_blueprint(history, url_prefix="/api")
    app.register_blueprint(diseases, url_prefix="/api")
    app.register_blueprint(pages)

    register_error_handlers(app)

    @app.after_request
    def add_security_header(response):
        # The browser must trust our file types and not guess its own.
        response.headers["X-Content-Type-Options"] = "nosniff"
        return response

    return app

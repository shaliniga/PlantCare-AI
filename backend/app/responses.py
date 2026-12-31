"""Gives every API response the same JSON shape.

Success: {"success": true,  "data": ...}
Error:   {"success": false, "error": {"code": "...", "message": "..."}}
"""
from flask import current_app, jsonify, request
from werkzeug.exceptions import HTTPException

from app.routes.pages import react_app


class ApiError(Exception):
    """Raise this anywhere to send a clear error message to the user."""

    def __init__(self, status, code, message):
        super().__init__(message)
        self.status = status
        self.code = code
        self.message = message


def success(data, status=200):
    return jsonify(success=True, data=data), status


def error(status, code, message):
    return jsonify(success=False, error={"code": code, "message": message}), status


# Friendly messages for errors that Flask raises itself.
HTTP_MESSAGES = {
    400: ("BAD_REQUEST", "The request could not be understood."),
    404: ("NOT_FOUND", "This API endpoint does not exist."),
    405: ("METHOD_NOT_ALLOWED", "This action is not allowed on this endpoint."),
    413: ("FILE_TOO_LARGE", "This image is larger than 5 MB. Choose a smaller image."),
}


def register_error_handlers(app):
    @app.errorhandler(ApiError)
    def handle_api_error(exc):
        return error(exc.status, exc.code, exc.message)

    @app.errorhandler(HTTPException)
    def handle_http_error(exc):
        if not request.path.startswith("/api/"):
            if exc.code == 404 and "." not in request.path:
                # Unknown page: let React show its "Page not found" page.
                page = current_app.make_response(react_app())
                if page.status_code == 200:
                    page.status_code = 404
                return page
            return exc
        code, message = HTTP_MESSAGES.get(
            exc.code, ("REQUEST_FAILED", "The request could not be completed.")
        )
        response, status = error(exc.code, code, message)
        if exc.code == 405 and exc.valid_methods:
            response.headers["Allow"] = ", ".join(exc.valid_methods)
        return response, status

    @app.errorhandler(Exception)
    def handle_unexpected_error(exc):
        # Full details go to the terminal for the developer. The user only
        # sees a general message, so file paths and code are never exposed.
        current_app.logger.error("Unexpected error", exc_info=exc)
        return error(500, "SERVER_ERROR", "Something went wrong. Please try again.")

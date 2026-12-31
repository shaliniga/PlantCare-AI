"""Server health, model status and disease prediction."""
import sqlite3

from flask import Blueprint, current_app, request

from app import database
from app.responses import success
from app.services import image_service, prediction_service

prediction = Blueprint("prediction", __name__)


@prediction.get("/health")
def health():
    return success({"status": "ok"})


@prediction.get("/model/status")
def model_status():
    return success(prediction_service.get_status())


def save_to_history(image, result):
    """Save a reliable result. Return False if saving failed."""
    filename = None
    try:
        filename = image_service.save_image(image)
        database.add_detection(filename, result["prediction"], result["confidence"])
        return True
    except (OSError, sqlite3.Error) as exc:
        # For example, the disk is full. The user should still see the result.
        current_app.logger.error("The result could not be saved", exc_info=exc)
        if filename:
            image_service.delete_image(filename)
        return False


@prediction.post("/predict")
def predict():
    # The form field that contains the file is called "image".
    image = image_service.read_image(request.files.get("image"))
    result = prediction_service.predict(image)
    # Uncertain results are not saved, because they would distort the statistics.
    result["saved"] = not result["uncertain"] and save_to_history(image, result)
    return success(result)

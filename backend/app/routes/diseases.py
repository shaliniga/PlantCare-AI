"""Disease library."""
from flask import Blueprint

from app.responses import ApiError, success
from app.services import disease_service

diseases = Blueprint("diseases", __name__)


@diseases.get("/diseases")
def list_diseases():
    return success(disease_service.get_all())


@diseases.get("/diseases/<disease_id>")
def get_disease(disease_id):
    disease = disease_service.get_by_id(disease_id)
    if disease is None:
        raise ApiError(404, "DISEASE_NOT_FOUND", "This disease is not in the library.")
    return success(disease)

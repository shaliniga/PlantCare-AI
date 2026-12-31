"""Detection history and dashboard statistics."""
from flask import Blueprint, request, url_for

from app import database
from app.responses import ApiError, success
from app.services import disease_service, image_service

history = Blueprint("history", __name__)

RECENT_COUNT = 5  # records shown on the dashboard
STATUS_FILTERS = {"": None, "healthy": True, "diseased": False}


def to_json(row):
    return {
        "id": row["id"],
        "image_url": url_for("pages.uploaded_image", filename=row["image_filename"]),
        "class_name": row["class_name"],
        "plant": row["plant_name"],
        "disease": row["disease_name"],
        "is_healthy": bool(row["is_healthy"]),
        "confidence": row["confidence"],
        "created_at": row["created_at"],
    }


@history.get("/history")
def list_history():
    status = request.args.get("status", "")
    if status not in STATUS_FILTERS:
        raise ApiError(400, "INVALID_FILTER", "Status must be healthy or diseased.")
    rows = database.list_detections(
        search=request.args.get("search", "").strip(),
        plant=request.args.get("plant", ""),
        is_healthy=STATUS_FILTERS[status],
    )
    # total counts all records, so the page can tell "nothing saved" from
    # "nothing matches the filters".
    return success({"items": [to_json(row) for row in rows],
                    "total": database.count_detections()})


# SQLite cannot store numbers of any size, so larger IDs are "not found".
@history.delete("/history/<int(max=999999999999):detection_id>")
def delete_detection(detection_id):
    filename = database.delete_detection(detection_id)
    if filename is None:
        raise ApiError(404, "RECORD_NOT_FOUND", "This record does not exist or was already deleted.")
    image_service.delete_image(filename)
    return success({"deleted": 1})


@history.delete("/history")
def clear_history():
    filenames = database.delete_all_detections()
    for filename in filenames:
        image_service.delete_image(filename)
    return success({"deleted": len(filenames)})


@history.get("/statistics")
def statistics():
    counts = {row["plant_name"]: row for row in database.count_by_plant()}
    # Include plants without records, so the chart always shows all three.
    by_plant = [
        {"plant": plant,
         "healthy": counts[plant]["healthy"] if plant in counts else 0,
         "diseased": counts[plant]["diseased"] if plant in counts else 0}
        for plant in disease_service.get_plants()
    ]
    healthy = sum(item["healthy"] for item in by_plant)
    diseased = sum(item["diseased"] for item in by_plant)
    return success({
        "total": healthy + diseased,
        "healthy": healthy,
        "diseased": diseased,
        "by_plant": by_plant,
        "by_disease": [
            {"plant": row["plant_name"], "disease": row["disease_name"], "count": row["count"]}
            for row in database.count_by_disease()
        ],
        "recent": [to_json(row) for row in database.list_recent(RECENT_COUNT)],
    })

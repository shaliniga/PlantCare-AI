"""Reads disease information from diseases.json."""
import json
from functools import lru_cache
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "diseases.json"


@lru_cache  # read the file once; it does not change while the server runs
def get_all():
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))


def get_by_class_name(class_name):
    """Find the entry for a PlantVillage class name, or None."""
    return next((item for item in get_all() if item["class_name"] == class_name), None)


def get_by_id(disease_id):
    """Find the entry for an ID such as "tomato-late-blight", or None."""
    return next((item for item in get_all() if item["id"] == disease_id), None)


def get_plants():
    """Return each supported plant once, in the order of the file."""
    return list(dict.fromkeys(item["plant"] for item in get_all()))

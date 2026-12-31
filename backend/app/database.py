"""All SQLite queries are in this file.

Values are always passed separately with ? and never joined into the SQL text.
SQLite then treats them only as data, which prevents SQL injection.
"""
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from flask import current_app, g

SCHEMA_FILE = Path(__file__).resolve().parent / "schema.sql"


def get_db():
    """Open one connection per request. g is Flask's storage for a request."""
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE_PATH"])
        g.db.row_factory = sqlite3.Row  # read columns by name
    return g.db


def close_db(_error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_app(app):
    """Create the database file and table if they do not exist yet."""
    app.teardown_appcontext(close_db)
    app.config["DATABASE_PATH"].parent.mkdir(parents=True, exist_ok=True)
    with app.app_context():
        get_db().executescript(SCHEMA_FILE.read_text(encoding="utf-8"))


def add_detection(image_filename, prediction, confidence):
    created_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    # "with db" saves the change, or undoes it if there is an error.
    with get_db() as db:
        db.execute(
            """INSERT INTO detections (image_filename, class_name, plant_name,
                                       disease_name, is_healthy, confidence, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (image_filename, prediction["class_name"], prediction["plant"],
             prediction["name"], int(prediction["is_healthy"]), confidence, created_at),
        )


def list_detections(search="", plant="", is_healthy=None):
    """Return matching records, newest first. Empty filters are ignored."""
    conditions, values = [], []
    if search:
        # instr() finds plain text, so % and _ have no special meaning.
        conditions.append("instr(lower(plant_name || ' ' || disease_name), lower(?)) > 0")
        values.append(search)
    if plant:
        conditions.append("plant_name = ?")
        values.append(plant)
    if is_healthy is not None:
        conditions.append("is_healthy = ?")
        values.append(int(is_healthy))

    # Only the fixed texts above are joined here, never user input.
    where = f"WHERE {' AND '.join(conditions)}" if conditions else ""
    return get_db().execute(
        f"SELECT * FROM detections {where} ORDER BY id DESC", values).fetchall()


def count_detections():
    return get_db().execute("SELECT COUNT(*) FROM detections").fetchone()[0]


def count_by_plant():
    """Return the number of healthy and diseased records of each plant."""
    return get_db().execute(
        """SELECT plant_name, SUM(is_healthy) AS healthy, SUM(1 - is_healthy) AS diseased
           FROM detections GROUP BY plant_name""").fetchall()


def count_by_disease():
    """Return the number of records of each disease, most frequent first."""
    return get_db().execute(
        """SELECT plant_name, disease_name, COUNT(*) AS count
           FROM detections WHERE is_healthy = 0
           GROUP BY plant_name, disease_name
           ORDER BY count DESC, plant_name, disease_name""").fetchall()


def list_recent(limit):
    return get_db().execute(
        "SELECT * FROM detections ORDER BY id DESC LIMIT ?", (limit,)).fetchall()


def delete_detection(detection_id):
    """Delete one record. Return its image file name, or None if not found."""
    with get_db() as db:
        row = db.execute(
            "SELECT image_filename FROM detections WHERE id = ?", (detection_id,)).fetchone()
        db.execute("DELETE FROM detections WHERE id = ?", (detection_id,))
    return row["image_filename"] if row else None


def delete_all_detections():
    """Delete every record and return the image file names."""
    with get_db() as db:
        db.execute("BEGIN IMMEDIATE")  # nothing can be added between the two steps
        rows = db.execute("SELECT image_filename FROM detections").fetchall()
        db.execute("DELETE FROM detections")
    return [row["image_filename"] for row in rows]

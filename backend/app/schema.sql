-- One row for each reliable prediction. Runs at every start, so it must not
-- change a table that already exists.
CREATE TABLE IF NOT EXISTS detections (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    image_filename TEXT    NOT NULL,
    class_name     TEXT    NOT NULL,
    plant_name     TEXT    NOT NULL,
    disease_name   TEXT    NOT NULL,
    is_healthy     INTEGER NOT NULL CHECK (is_healthy IN (0, 1)),
    confidence     REAL    NOT NULL CHECK (confidence BETWEEN 0 AND 1),
    created_at     TEXT    NOT NULL  -- UTC, for example 2026-12-30T10:15:00Z
);

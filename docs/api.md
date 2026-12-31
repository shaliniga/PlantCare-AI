# API documentation

Base address: `http://127.0.0.1:5000`. There is no login, because the
application runs on one computer.

## Response format

Every response is JSON in one of two shapes:

```json
{ "success": true, "data": {} }
```

```json
{ "success": false, "error": { "code": "RECORD_NOT_FOUND", "message": "This record does not exist or was already deleted." } }
```

## Endpoints

| Method | Address | Purpose |
|---|---|---|
| GET | `/api/health` | Is the server running? |
| GET | `/api/model/status` | Are the model files present? |
| POST | `/api/predict` | Check a leaf photo |
| GET | `/api/history` | List saved detections |
| DELETE | `/api/history/:id` | Delete one detection and its photo |
| DELETE | `/api/history` | Delete all detections and photos |
| GET | `/api/statistics` | Numbers for the dashboard |
| GET | `/api/diseases` | All 10 library entries |
| GET | `/api/diseases/:id` | One library entry |

### GET /api/health

```json
{ "success": true, "data": { "status": "ok" } }
```

### GET /api/model/status

`ready` means the files are present. `loaded` becomes `true` after the first prediction.

```json
{ "success": true, "data": { "ready": true, "loaded": false } }
```

### POST /api/predict

Send the photo as form data in a field named `image` (JPG, JPEG or PNG, up to 5 MB).

```bash
curl -F "image=@backend/tests/samples/tomato_late_blight.jpg" http://127.0.0.1:5000/api/predict
```

On Windows PowerShell, use `curl.exe`.

| Field in `data` | Meaning |
|---|---|
| `supported_leaf` | `false` if the photo does not look like a supported leaf |
| `uncertain` | `true` if no disease is named |
| `confidence` | 0 to 1, or `null` if the leaf check rejected the photo |
| `threshold` | Minimum confidence for a result |
| `prediction` | The library entry of the disease, or `null` |
| `saved` | Whether the detection was added to the history |

**Reliable result** (lists shortened):

```json
{
  "success": true,
  "data": {
    "supported_leaf": true,
    "uncertain": false,
    "confidence": 0.9967,
    "threshold": 0.7,
    "prediction": {
      "id": "tomato-late-blight",
      "class_name": "Tomato___Late_blight",
      "plant": "Tomato",
      "name": "Late Blight",
      "is_healthy": false,
      "description": "...",
      "symptoms": ["..."],
      "causes": ["..."],
      "treatment": ["..."],
      "prevention": ["..."],
      "references": [{ "title": "...", "url": "https://..." }]
    },
    "saved": true
  }
}
```

**Uncertain result:**

```json
{ "success": true, "data": { "supported_leaf": true, "uncertain": true, "confidence": 0.6134, "threshold": 0.7, "prediction": null, "saved": false } }
```

**Not a supported leaf:**

```json
{ "success": true, "data": { "supported_leaf": false, "uncertain": true, "confidence": null, "threshold": 0.7, "prediction": null, "saved": false } }
```

### GET /api/history

Optional filters: `search` (plant or disease), `plant`, and `status` (`healthy`
or `diseased`). Example: `/api/history?plant=Potato&status=diseased`.
`total` counts all records, not only the matching ones.

```json
{
  "success": true,
  "data": {
    "items": [{
      "id": 2,
      "image_url": "/uploads/d0df569460194782b7679bd6c6ec43b0.jpg",
      "class_name": "Potato___Early_blight",
      "plant": "Potato",
      "disease": "Early Blight",
      "is_healthy": false,
      "confidence": 0.9977,
      "created_at": "2026-12-31T09:46:32Z"
    }],
    "total": 3
  }
}
```

### DELETE /api/history/:id and DELETE /api/history

Both return the number of deleted records. **Deleted records cannot be restored.**

```json
{ "success": true, "data": { "deleted": 1 } }
```

### GET /api/statistics

`recent` contains up to five records in the same form as the history.

```json
{
  "success": true,
  "data": {
    "total": 3,
    "healthy": 1,
    "diseased": 2,
    "by_plant": [
      { "plant": "Tomato", "healthy": 0, "diseased": 1 },
      { "plant": "Potato", "healthy": 0, "diseased": 1 },
      { "plant": "Bell Pepper", "healthy": 1, "diseased": 0 }
    ],
    "by_disease": [
      { "plant": "Potato", "disease": "Early Blight", "count": 1 },
      { "plant": "Tomato", "disease": "Late Blight", "count": 1 }
    ],
    "recent": []
  }
}
```

### GET /api/diseases and GET /api/diseases/:id

An entry has the same fields as `prediction` above. IDs are, for example,
`tomato-late-blight` and `bell-pepper-healthy`.

## Errors

| Status | Code | Reason |
|---|---|---|
| 400 | `NO_IMAGE` | No file was sent |
| 400 | `EMPTY_FILE` | The file is empty |
| 400 | `INVALID_IMAGE` | The content is not a readable JPEG or PNG |
| 400 | `IMAGE_DIMENSIONS_TOO_LARGE` | More than 64 million pixels |
| 400 | `INVALID_FILTER` | `status` is not `healthy` or `diseased` |
| 400 | `BAD_REQUEST` | The request cannot be understood |
| 404 | `RECORD_NOT_FOUND` | No detection has this ID |
| 404 | `DISEASE_NOT_FOUND` | No library entry has this ID |
| 404 | `NOT_FOUND` | The address does not exist |
| 405 | `METHOD_NOT_ALLOWED` | For example, GET on `/api/predict` |
| 413 | `FILE_TOO_LARGE` | The file is larger than 5 MB |
| 415 | `UNSUPPORTED_TYPE` | The file extension is not allowed |
| 500 | `SERVER_ERROR` | Unexpected error; details appear only in the terminal |
| 503 | `MODEL_UNAVAILABLE` | Model files are missing or damaged |

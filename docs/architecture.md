# PlantCare AI – Requirements and Architecture

## 1. What the system does

A user uploads or captures a photo of a tomato, potato or bell pepper leaf. A
trained MobileNetV2 model classifies it into one of 10 categories. The
application shows the result with its confidence, explains the disease, gives
general recommendations and saves the detection to a history.

## 2. Architecture

The frontend is a React application written in JavaScript. Vite builds it into
plain HTML, CSS and JavaScript files. One Flask application serves those files
and the REST API, so there is only one program to start for a demonstration and
no cross-origin (CORS) setup. Node.js is a development tool only: it builds the
frontend and is not a second server.

![System architecture](diagrams/architecture.png)

Each layer has one job:

| Layer | Job | Does not |
|---|---|---|
| Routes | Read the request, call services, choose the HTTP status | Contain SQL or model code |
| Services | Image checks, prediction, disease lookup | Know about HTTP |
| Database | Run parameterized SQL queries | Contain business rules |
| ML scripts | Prepare data, train, evaluate | Run inside the web application |

Training and the web application are connected only by the files in `ml/models/`.

### What happens during a prediction

1. JavaScript checks the file type and size, then sends it to `POST /api/predict`.
2. The server checks again, because browser checks can be bypassed. Pillow must
   be able to decode the file as a real JPEG or PNG.
3. The image is converted to RGB, resized to 224 × 224 and preprocessed exactly as in training.
4. The model runs once and returns 1,280 features and 10 probabilities.
5. The leaf check uses the features to decide whether this is a leaf of a
   supported plant. If not, no disease is named and nothing is saved.
6. The highest probability is the prediction. Below the threshold: return an
   "uncertain" result and do not save it.
7. Otherwise: save the image under a random name, add a history row, and return
   the result with the disease information.

If the model file is missing, the API returns 503. It never invents a prediction.

## 3. Folder structure

```text
plantAI/
├── README.md                       Setup and usage
├── requirements.txt                Python dependencies for backend and ml
│
├── frontend/                       Everything the user sees (React)
│   ├── package.json                JavaScript dependencies and commands
│   ├── vite.config.js              Development server and build settings
│   ├── index.html                  The single HTML page React fills in
│   ├── public/                     Files copied unchanged, such as the icon
│   ├── src/
│   │   ├── main.jsx                Starts React
│   │   ├── App.jsx                 Shared layout and page addresses
│   │   ├── api.js                  All calls to the Flask API
│   │   ├── pages/                  One file for each page
│   │   ├── components/             Reusable parts: Navbar, ImageDropzone, ...
│   │   ├── data/classes.js         The 10 supported categories
│   │   ├── utils/validateImage.js  File type and size checks
│   │   └── styles/                 base.css, components.css, pages.css
│   └── dist/                       Built files that Flask serves (not in git)
│
├── backend/                        Flask server and REST API
│   ├── run.py                      Starts the application
│   ├── config.py                   Settings: paths, 5 MB limit, confidence threshold
│   ├── app/
│   │   ├── __init__.py             Creates the Flask app and registers routes
│   │   ├── responses.py            Consistent JSON responses and error handling
│   │   ├── database.py             SQLite connection and queries
│   │   ├── schema.sql              Table definition
│   │   ├── routes/
│   │   │   ├── pages.py            Built React files and uploaded images
│   │   │   ├── prediction.py       /api/health, /api/model/status, /api/predict
│   │   │   ├── history.py          /api/history, /api/statistics
│   │   │   └── diseases.py         /api/diseases
│   │   ├── services/
│   │   │   ├── image_service.py    Image validation and safe saving
│   │   │   ├── prediction_service.py   Loads the model once and predicts
│   │   │   └── disease_service.py  Reads diseases.json
│   │   └── data/diseases.json      Information for all 10 classes
│   ├── instance/                   Database and uploads (not in git)
│   └── tests/                      pytest tests
│
├── ml/                             Machine learning, run separately
│   ├── classes.py                  The 10 class names in model output order
│   ├── download_dataset.py         Downloads only the 10 classes
│   ├── prepare_dataset.py          Selects 10 classes, removes duplicates, splits
│   ├── train.py                    Trains and saves the model
│   ├── evaluate.py                 Tests the model and creates reports
│   ├── download_leaf_check.py      Downloads the photos in leaf_check_images.csv
│   ├── train_leaf_check.py         Trains and tests the leaf check
│   ├── data.py                     Loads and resizes the images in splits.csv
│   ├── splits.csv                  Which set each image belongs to
│   ├── tests/                      Tests for the dataset split
│   ├── dataset/                    PlantVillage images (not in git)
│   ├── models/                     plant_disease_model.keras, class_labels.json, leaf_check.npz
│   └── reports/                    Graphs, confusion matrix, classification report
│
└── docs/                           Project documentation
```

The frontend and backend code are separate, but Flask serves both, so one
command (`python backend/run.py`) starts the whole project after the frontend is built.

## 4. Classes

These are the exact folder names in `raw/color` of the
[PlantVillage repository](https://github.com/spMohanty/PlantVillage-Dataset),
counted on 30 December 2026.

| PlantVillage folder | Displayed as | Images |
|---|---|---:|
| `Pepper,_bell___Bacterial_spot` | Bell Pepper – Bacterial Spot | 997 |
| `Pepper,_bell___healthy` | Bell Pepper – Healthy | 1,478 |
| `Potato___Early_blight` | Potato – Early Blight | 1,000 |
| `Potato___Late_blight` | Potato – Late Blight | 1,000 |
| `Potato___healthy` | Potato – Healthy | 152 |
| `Tomato___Bacterial_spot` | Tomato – Bacterial Spot | 2,127 |
| `Tomato___Early_blight` | Tomato – Early Blight | 1,000 |
| `Tomato___Late_blight` | Tomato – Late Blight | 1,909 |
| `Tomato___Leaf_Mold` | Tomato – Leaf Mold | 952 |
| `Tomato___healthy` | Tomato – Healthy | 1,591 |
| **Total** | | **12,206** |

**Keeping the mapping consistent:** training writes `class_labels.json`
(output number → folder name). Every entry in `diseases.json` stores the same
folder name. The application checks that they match when it loads the model, and
refuses to predict if they do not.

## 5. Machine learning plan

| Step | Decision |
|---|---|
| Split | 70% / 15% / 15%, fixed seed, done **by leaf** |
| Input | 224 × 224 RGB, MobileNetV2 preprocessing (pixels scaled to −1…1) |
| Augmentation | Flip, rotation, zoom, contrast; training images only |
| Model | Frozen MobileNetV2 → global average pooling → dropout → 10-output softmax |
| Training | Up to 15 epochs, early stopping, save the best checkpoint |
| Evaluation | Test set used only after training: accuracy, precision, recall, F1, confusion matrix |

**Why split by leaf?** PlantVillage has several photos of the same leaf,
usually 4 and up to 17 for bell pepper. With a random split, one leaf could be
in both training and testing, making the test score look better than it is.
The split is made by `ml/prepare_dataset.py` as follows:

1. The dataset's `leaf-map.json` identifies the leaf for 87% of the images.
2. Many other file names contain a leaf number. `GH_HL Leaf 259.1` is photo 1 of
   leaf 259.
3. For 916 images the leaf is unknown or its record is unreliable. Most are
   Tomato Late Blight and Tomato Bacterial Spot. These are used **only for
   training**, never for validation or testing.

The script leaves out 14 duplicate files and 2 healthy tomato leaves that
PlantVillage stores in the Late Blight folder by mistake.

| Class | Training | Validation | Test |
|---|---:|---:|---:|
| Bell Pepper – Bacterial Spot | 696 | 151 | 150 |
| Bell Pepper – Healthy | 1,031 | 224 | 223 |
| Potato – Early Blight | 696 | 152 | 152 |
| Potato – Late Blight | 696 | 152 | 152 |
| Potato – Healthy | 104 | 24 | 24 |
| Tomato – Bacterial Spot | 1,487 | 320 | 320 |
| Tomato – Early Blight | 697 | 151 | 152 |
| Tomato – Late Blight | 1,328 | 285 | 286 |
| Tomato – Leaf Mold | 664 | 144 | 144 |
| Tomato – Healthy | 1,106 | 239 | 240 |
| **Total (12,190)** | **8,505** | **1,842** | **1,843** |

**Remaining risk:** the leaf records are not perfect. Comparing the pictures
showed a few leaves that still appear in two sets under different leaf numbers,
mostly healthy tomato and pepper leaves. The effect on the test score should be
small, but mention it as a limitation.

**Unbalanced classes:** Potato Healthy has 152 images and Tomato Bacterial Spot
has 2,127. Class weights will make mistakes on small classes count more. The
Potato Healthy test set has only 24 images, so its score will be
less certain than the others.

**Result (30 December 2026):** training stopped after 13 epochs and the model
from epoch 10 was kept. Accuracy on the 1,843 test images is **91.7%**, with a
macro-average F1-score of 0.901. The weakest results are Tomato Early Blight
(F1 0.804) and Potato Healthy (F1 0.787, only 24 test images). The model finds
75.2% of the Tomato Late Blight images. Full results are in `ml/reports/`.

### Leaf check

The disease model must choose one of its 10 classes, so without help it names a
disease even for a photo of a chair. The leaf check stops this. MobileNetV2
describes each photo with 1,280 numbers before the last layer. A logistic
regression uses the same numbers to answer yes or no: is this a leaf of a
supported plant? One run of the model gives both answers.

It learned from 2,000 PlantVillage training leaves, 270 garden photos of
supported plants, 918 objects, 375 leaves of other plants and 60 plain images.
The test photos show other kinds of objects and other plant species:

| Unseen test photos | Photos | Correct |
|---|---:|---:|
| Supported leaves (PlantVillage), accepted | 1,843 | 98.9% |
| Supported leaves (garden photos), accepted | 75 | 93.3% |
| Objects and animals, rejected | 918 | 99.6% |
| Everyday photos, rejected | 300 | 99.3% |
| Leaves of other plants, rejected | 200 | 77.5% |

## 6. Database

One table is enough. Disease descriptions stay in JSON because they do not
change while the application runs.

| Column in `detections` | Type | Meaning |
|---|---|---|
| `id` | INTEGER PRIMARY KEY | Record number |
| `image_filename` | TEXT | Random, safe file name |
| `class_name` | TEXT | PlantVillage folder name; links to `diseases.json` |
| `plant_name` | TEXT | Used for search and statistics |
| `disease_name` | TEXT | Used for search and statistics |
| `is_healthy` | INTEGER | 1 = healthy, 0 = diseased |
| `confidence` | REAL | 0 to 1 |
| `created_at` | TEXT | UTC date and time |

## 7. REST API

| Method and path | Purpose | Main statuses |
|---|---|---|
| `GET /api/health` | Is the server running? | 200 |
| `GET /api/model/status` | Is the model available? | 200 |
| `POST /api/predict` | Predict from an image | 200, 400, 413, 415, 503 |
| `GET /api/history` | List, search and filter | 200 |
| `DELETE /api/history/:id` | Delete one record | 200, 404 |
| `DELETE /api/history` | Clear history | 200 |
| `GET /api/statistics` | Dashboard values | 200 |
| `GET /api/diseases` | List diseases | 200 |
| `GET /api/diseases/:id` | One disease | 200, 404 |

Send the image for `POST /api/predict` as form data in a field named `image`.
`GET /api/history` accepts `search`, `plant` and `status` (`healthy` or
`diseased`), for example `/api/history?plant=Tomato&status=diseased`.

A prediction looks like this. When the photo is not a supported leaf,
`supported_leaf` is `false`, and `confidence` and `prediction` are `null`. When the confidence is below the threshold,
`uncertain` is `true` and `prediction` is `null`. `saved` tells whether the
result was added to the history.

```json
{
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
```

Every response has one of two shapes:

```json
{ "success": true, "data": {} }
```

```json
{ "success": false, "error": { "code": "INVALID_IMAGE", "message": "Please upload a JPG or PNG image." } }
```

## 8. Design decisions

| Decision | Reason |
|---|---|
| React with Vite | Pages are built from reusable components; JavaScript only, no TypeScript |
| `sqlite3` without an ORM | Built into Python, and the SQL can be shown in the viva |
| Chart.js installed with npm | It is included in the build, so the demonstration works without internet |
| Threshold is 0.70 | On validation images, 88.2% of results pass it and 96.6% of those are correct |
| Separate leaf check instead of an 11th class | The disease model and its test results stay unchanged |
| Uncertain results are not saved | They would make the dashboard statistics unreliable |
| No login | Not in the requirements; it is a local, single-user application |

## 9. Limitations known before we start

- The leaf check rejects almost all photos that are not leaves, but about 1 in 5
  leaves of other plants still pass and can get a wrong result.
- PlantVillage photos show single leaves on plain backgrounds, and results on
  garden photos are much worse. On 345 PlantDoc photos of the supported classes,
  the most likely class was correct for only 25%. Training with garden photos is
  the most useful future improvement.
- Recommendations are general information, not professional agricultural advice.

## 10. Phases

| Phase | Result |
|---|---|
| 1 | Requirements, architecture, folders |
| 2 | Responsive pages |
| 3 | Flask API structure and image validation |
| 4 | Dataset preparation and class mapping |
| 5 | Model training and evaluation |
| 6 | Prediction API using the trained model |
| 7 | Pages connected to the API |
| 8 | SQLite detection history |
| 9 | Dashboard and disease library |
| 10 | Testing and bug fixing |
| 11 | Report, diagrams, viva questions, demonstration script |

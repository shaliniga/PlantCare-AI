# PlantCare AI

Smart plant disease detection and recommendation system for tomato, potato and
bell pepper leaves. Final-year BSc Computer Science project.

**Status:** complete.

| Document | Content |
|---|---|
| Project report ([Word](docs/project-report.docx), [Markdown](docs/project-report.md)) | Full report text with figures |
| [Abstract](docs/abstract.md) | One-page summary |
| [Architecture](docs/architecture.md) | Design, database and decisions |
| [API](docs/api.md) | All endpoints and errors |
| [Model evaluation](docs/model-evaluation.md) | Results of the model and the leaf check |
| [Test cases](docs/test-cases.md) | Test cases and results |
| [Viva questions](docs/viva-questions.md) | 30 questions with answers |
| [Demonstration script](docs/demo-script.md) | What to show and say |

Diagrams are in `docs/diagrams`: the `.png` files are for the report, and the
`.mmd` files are their editable [Mermaid](https://mermaid.live) sources.

## Install

Python **3.11** (64-bit) and Node.js **22.12 or newer** are required.
Run all commands from the project folder unless told otherwise.

### Ubuntu

Recent Ubuntu versions do not include Python 3.11.
[uv](https://docs.astral.sh/uv/) is a free tool that installs it without
changing the system Python.

```bash
uv venv --python 3.11 --seed .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Windows (PowerShell)

With 64-bit Python 3.11 installed:

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

If PowerShell blocks the activation script, run
`Set-ExecutionPolicy -Scope Process RemoteSigned` and try again.

## Build the frontend

The same commands work on Ubuntu and Windows:

```bash
cd frontend
npm install
npm run build
cd ..
```

## Run

With the virtual environment activated:

```bash
python backend/run.py
```

Open <http://127.0.0.1:5000>. Press Ctrl+C in the terminal to stop.

Run `npm run build` again after changing frontend code. To see changes
immediately while developing, keep Flask running, then run `npm run dev` inside
`frontend` in a second terminal and open <http://localhost:5173>.

### Try the prediction API

While the application is running, send a sample image from a second terminal:

```bash
curl -F "image=@backend/tests/samples/tomato_late_blight.jpg" http://127.0.0.1:5000/api/predict
```

On Windows PowerShell, type `curl.exe` instead of `curl`. The first prediction
takes a few seconds because the model is loaded; later ones are fast.

### Where your data is stored

The history is in `backend/instance/plantcare.db` and the photos are in
`backend/instance/uploads/`. Both stay on this computer and are not added to git.
Use **Clear history** on the History page to delete them.

## Prepare the dataset

Only needed to train the model. [Git](https://git-scm.com) must be installed.
The download uses about 450 MB of disk space.

```bash
python ml/download_dataset.py
python ml/prepare_dataset.py
```

The images come from the
[PlantVillage dataset](https://github.com/spMohanty/PlantVillage-Dataset)
(Mohanty, Hughes and Salathé, 2016, *Using Deep Learning for Image-Based Plant
Disease Detection*). Cite this paper in the project report.

## Train and evaluate the model

A trained model is already in `ml/models/`. To train it again (about 20 minutes
on an 8-core laptop, no graphics card needed):

```bash
python ml/train.py
python ml/evaluate.py
```

If training is interrupted, run `train.py` again and it continues after the last
finished epoch. Results are saved in `ml/reports/`.

### The leaf check

A second, very small classifier rejects photos that are not a leaf of a
supported plant. It is already trained. To repeat it (about 200 MB of downloads):

```bash
python ml/download_leaf_check.py
python ml/train_leaf_check.py
```

The photos come from Caltech-101, PlantVillage, PlantDoc, COCO and Lorem Picsum.
Mention these sources in the project report. The sample `not_a_leaf.jpg` is by
Alejandro Escamilla (Unsplash).

### Google Colab, if your computer is slow

1. Upload the `ml` folder to Google Drive **without** `ml/dataset`.
2. In a new Colab notebook, choose Runtime > Change runtime type > GPU.
3. Run this in a cell, changing the path if your folder is elsewhere:

```python
from google.colab import drive
drive.mount('/content/drive')
!cp -r /content/drive/MyDrive/ml /content/ml
!pip install -q tensorflow==2.22.1 keras==3.16.0
!python /content/ml/download_dataset.py
!python /content/ml/train.py && python /content/ml/evaluate.py
!cp -r /content/ml/models /content/ml/reports /content/drive/MyDrive/ml/
```

4. Copy `models` and `reports` from Google Drive back into the project's `ml` folder.

## Test

```bash
python -m pytest backend/tests ml/tests
```

"""Measure the trained model on test images it has never seen.

Run after train.py:  python ml/evaluate.py

Creates in ml/reports/:
  evaluation.txt         accuracy, precision, recall, F1 and threshold results
  confusion_matrix.png   which classes are confused with each other

Do not change the model to improve these test results. The test would then no
longer be independent. Use the validation results for such decisions.
"""
import sys

import keras
import matplotlib
import numpy as np
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

from classes import CLASS_NAMES
from data import MODEL_FILE, REPORTS_DIR, load_split, make_dataset

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

THRESHOLDS = (0.0, 0.5, 0.6, 0.7, 0.8, 0.9)


def readable(class_name):
    """Tomato___Late_blight -> Tomato: Late blight"""
    plant, disease = class_name.split("___")
    plant = plant.replace(",_bell", "")
    return f"{plant}: {disease.replace('_', ' ').capitalize()}"


def predict_split(model, split):
    """Return the correct class numbers and the predicted probabilities."""
    paths, labels = load_split(split)
    return np.array(labels), model.predict(make_dataset(paths, labels), verbose=2)


def threshold_table(labels, probabilities):
    """Show what happens when results below a confidence limit are 'uncertain'."""
    confidence = probabilities.max(axis=1)
    correct = probabilities.argmax(axis=1) == labels
    lines = ["Threshold   Shown as a result   Correct among those"]
    for threshold in THRESHOLDS:
        shown = confidence >= threshold
        accuracy = f"{correct[shown].mean():.1%}" if shown.any() else "-"
        lines.append(f"{threshold:9.0%}   {shown.mean():15.1%}   {accuracy:>19}")
    return "\n".join(lines)


def save_confusion_matrix(labels, predicted, filename):
    counts = confusion_matrix(labels, predicted, labels=range(len(CLASS_NAMES)))
    # Colour by share of the real class, because class sizes differ a lot.
    share = counts / np.maximum(counts.sum(axis=1, keepdims=True), 1)
    names = [readable(name) for name in CLASS_NAMES]
    blues = LinearSegmentedColormap.from_list("blues", ["#ffffff", "#84b9f3", "#0f4a96"])

    figure, axis = plt.subplots(figsize=(9.5, 8))
    picture = axis.imshow(share, cmap=blues, vmin=0, vmax=1)
    for row in range(len(names)):
        for column in range(len(names)):
            if counts[row, column]:
                axis.text(column, row, counts[row, column], ha="center", va="center",
                          color="#ffffff" if share[row, column] > 0.6 else "#191919")
    axis.set_xticks(range(len(names)), names, rotation=45, ha="right")
    axis.set_yticks(range(len(names)), names)
    axis.set_xlabel("Predicted by the model", color="#666666")
    axis.set_ylabel("Real class", color="#666666")
    axis.set_title("Confusion matrix (number of test images)", loc="left", color="#191919")
    axis.set_xticks(np.arange(len(names) + 1) - 0.5, minor=True)
    axis.set_yticks(np.arange(len(names) + 1) - 0.5, minor=True)
    axis.grid(which="minor", color="#e7e7e7")
    axis.tick_params(which="both", length=0)
    axis.spines[:].set_visible(False)
    bar = figure.colorbar(picture, shrink=0.7, format=matplotlib.ticker.PercentFormatter(1))
    bar.set_label("Share of the real class", color="#666666")
    bar.outline.set_visible(False)
    figure.tight_layout()
    figure.savefig(REPORTS_DIR / filename, dpi=150)
    plt.close(figure)


def main():
    if not MODEL_FILE.is_file():
        sys.exit("No trained model found. Run python ml/train.py first.")
    model = keras.models.load_model(MODEL_FILE)

    labels, probabilities = predict_split(model, "test")
    predicted = probabilities.argmax(axis=1)
    validation_labels, validation_probabilities = predict_split(model, "validation")

    report = f"""PlantCare AI - model evaluation

TEST SET ({len(labels)} images not used for training or validation)
Accuracy: {accuracy_score(labels, predicted):.4f}

{classification_report(labels, predicted, labels=range(len(CLASS_NAMES)),
                       target_names=[readable(name) for name in CLASS_NAMES],
                       digits=3, zero_division=0)}
CONFIDENCE THRESHOLD (validation set, {len(validation_labels)} images)
Use this table to choose the threshold of the web application.

{threshold_table(validation_labels, validation_probabilities)}
"""
    (REPORTS_DIR / "evaluation.txt").write_text(report, encoding="utf-8")
    save_confusion_matrix(labels, predicted, "confusion_matrix.png")
    print(report)
    print(f"Saved the results in {REPORTS_DIR}")


if __name__ == "__main__":
    main()

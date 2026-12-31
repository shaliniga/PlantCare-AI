"""Train the plant disease model with transfer learning.

Run after prepare_dataset.py:  python ml/train.py

MobileNetV2 has already learned to see edges, textures and shapes from the
ImageNet photos. We keep that knowledge frozen and train only a small new
classifier for our 10 classes.

If training is interrupted, run the same command again: it continues after the
last finished epoch.
"""
import csv
import json
import shutil

import keras
import matplotlib
import numpy as np
from keras import layers
from sklearn.utils.class_weight import compute_class_weight

from classes import CLASS_NAMES
from data import (IMAGE_SIZE, LABELS_FILE, MODEL_FILE, REPORTS_DIR, SEED,
                  load_split, make_dataset)

matplotlib.use("Agg")  # save graphs to files without opening a window
import matplotlib.pyplot as plt  # noqa: E402

EPOCHS = 15
LEARNING_RATE = 0.001
BACKUP_DIR = MODEL_FILE.parent / "backup"
HISTORY_FILE = REPORTS_DIR / "training_history.csv"


def build_model():
    # Random changes create new versions of the training photos. Keras applies
    # these layers during training only; they do nothing in validation,
    # testing and prediction.
    augmentation = keras.Sequential([
        layers.RandomFlip("horizontal_and_vertical"),
        layers.RandomRotation(0.1),
        layers.RandomZoom(0.15),
        layers.RandomContrast(0.2),
        layers.RandomBrightness(0.15),
    ], name="augmentation")

    base = keras.applications.MobileNetV2(
        input_shape=(*IMAGE_SIZE, 3), include_top=False, weights="imagenet")
    base.trainable = False

    inputs = keras.Input((*IMAGE_SIZE, 3), name="image")
    x = augmentation(inputs)
    # MobileNetV2 preprocessing: change 0...255 to -1...1. It is part of the
    # model, so training and the web application can never do it differently.
    x = layers.Rescaling(1 / 127.5, offset=-1)(x)
    x = base(x, training=False)
    x = layers.GlobalAveragePooling2D()(x)
    x = layers.Dropout(0.2)(x)  # reduces overfitting
    outputs = layers.Dense(len(CLASS_NAMES), activation="softmax")(x)

    model = keras.Model(inputs, outputs, name="plantcare")
    model.compile(
        optimizer=keras.optimizers.Adam(LEARNING_RATE),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    return model


def read_history():
    if not HISTORY_FILE.exists():
        return []
    with HISTORY_FILE.open(newline="") as file:
        return list(csv.DictReader(file))


def save_graph(rows, measure, title, filename):
    """Draw training and validation values for every epoch."""
    epochs = [int(row["epoch"]) + 1 for row in rows]
    figure, axis = plt.subplots(figsize=(7, 4.2))
    for column, label, color, marker in (
        (measure, "Training", "#257de0", "o"),
        (f"val_{measure}", "Validation", "#f47230", "s"),
    ):
        axis.plot(epochs, [float(row[column]) for row in rows],
                  label=label, color=color, marker=marker, markersize=6, linewidth=2)
    axis.set_title(title, loc="left", color="#191919")
    axis.set_xlabel("Epoch", color="#666666")
    axis.set_ylabel(measure.capitalize(), color="#666666")
    axis.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True))
    axis.tick_params(colors="#666666")
    axis.grid(axis="y", color="#e7e7e7")
    axis.set_axisbelow(True)
    axis.spines[["top", "right", "left"]].set_visible(False)
    axis.legend(frameon=False)
    figure.tight_layout()
    figure.savefig(REPORTS_DIR / filename, dpi=150)
    plt.close(figure)


def main():
    keras.utils.set_random_seed(SEED)
    REPORTS_DIR.mkdir(exist_ok=True)
    MODEL_FILE.parent.mkdir(exist_ok=True)

    train_paths, train_labels = load_split("train")
    validation_paths, validation_labels = load_split("validation")
    train_data = make_dataset(train_paths, train_labels, shuffle=True)
    validation_data = make_dataset(validation_paths, validation_labels)
    print(f"Training images: {len(train_paths)}, validation images: {len(validation_paths)}")

    # Output number -> class name, read by the web application.
    LABELS_FILE.write_text(
        json.dumps(dict(enumerate(CLASS_NAMES)), indent=2), encoding="utf-8")

    # Small classes get a larger weight, so the model cannot ignore them.
    numbers = np.arange(len(CLASS_NAMES))
    weights = compute_class_weight("balanced", classes=numbers, y=train_labels)
    class_weight = dict(zip(numbers.tolist(), weights.tolist()))

    model = build_model()
    model.summary()

    if not BACKUP_DIR.exists():
        HISTORY_FILE.unlink(missing_ok=True)  # a new training run starts
    # When continuing, a worse epoch must not replace the best saved model.
    best_loss = min((float(row["val_loss"]) for row in read_history()), default=None)

    model.fit(
        train_data,
        validation_data=validation_data,
        epochs=EPOCHS,
        class_weight=class_weight,
        shuffle=False,  # make_dataset already shuffles the training images
        verbose=2,
        callbacks=[
            # Keep the version with the lowest validation loss.
            keras.callbacks.ModelCheckpoint(
                MODEL_FILE, monitor="val_loss", save_best_only=True,
                initial_value_threshold=best_loss),
            # Stop when validation has not improved for 3 epochs.
            keras.callbacks.EarlyStopping(monitor="val_loss", patience=3, verbose=1),
            keras.callbacks.CSVLogger(HISTORY_FILE, append=True),
            keras.callbacks.BackupAndRestore(BACKUP_DIR),
        ],
    )
    shutil.rmtree(BACKUP_DIR, ignore_errors=True)

    rows = read_history()
    save_graph(rows, "accuracy", "Training and validation accuracy", "accuracy.png")
    save_graph(rows, "loss", "Training and validation loss", "loss.png")
    best = min(rows, key=lambda row: float(row["val_loss"]))
    print(f"\nBest epoch: {int(best['epoch']) + 1}, "
          f"validation accuracy: {float(best['val_accuracy']):.4f}")
    print(f"Saved {MODEL_FILE}\nNow run: python ml/evaluate.py")


if __name__ == "__main__":
    main()

"""Loads the images listed in splits.csv. Used by train.py and evaluate.py."""
import csv
from pathlib import Path

import tensorflow as tf

from classes import CLASS_NAMES

ML_DIR = Path(__file__).resolve().parent
IMAGE_DIR = ML_DIR / "dataset" / "PlantVillage-Dataset" / "raw" / "color"
SPLITS_FILE = ML_DIR / "splits.csv"
MODEL_FILE = ML_DIR / "models" / "plant_disease_model.keras"
LABELS_FILE = ML_DIR / "models" / "class_labels.json"
REPORTS_DIR = ML_DIR / "reports"

IMAGE_SIZE = (224, 224)
BATCH_SIZE = 32
SEED = 42


def load_split(split):
    """Return the image paths and class numbers of one split."""
    with SPLITS_FILE.open(encoding="utf-8", newline="") as file:
        rows = [row for row in csv.DictReader(file) if row["split"] == split]
    paths = [str(IMAGE_DIR / row["path"]) for row in rows]
    labels = [CLASS_NAMES.index(row["class_name"]) for row in rows]
    return paths, labels


def read_image(path, label):
    """Decode one image and resize it. Pixel values stay between 0 and 255."""
    image = tf.io.decode_image(tf.io.read_file(path), channels=3, expand_animations=False)
    # antialias keeps large photos smooth when they are made smaller.
    image = tf.image.resize(image, IMAGE_SIZE, antialias=True)
    return tf.ensure_shape(image, (*IMAGE_SIZE, 3)), label


def make_dataset(paths, labels, shuffle=False):
    dataset = tf.data.Dataset.from_tensor_slices((paths, labels))
    if shuffle:
        dataset = dataset.shuffle(len(paths), seed=SEED)
    dataset = dataset.map(read_image, num_parallel_calls=tf.data.AUTOTUNE)
    return dataset.batch(BATCH_SIZE).prefetch(tf.data.AUTOTUNE)

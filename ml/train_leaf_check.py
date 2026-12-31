"""Train the leaf check: "is this a leaf of a supported plant?"

Run after train.py and download_leaf_check.py:  python ml/train_leaf_check.py

The disease model must always choose one of its 10 classes, even for a photo of
a car. The leaf check runs first and stops such photos.

MobileNetV2 already describes every photo with 1,280 numbers (features) inside
the disease model. We train a small yes/no classifier (logistic regression) on
those numbers, so the disease model itself does not change.
"""
import random
from concurrent.futures import ThreadPoolExecutor

import keras
import numpy as np
import tensorflow as tf
from PIL import Image, ImageOps
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

from data import BATCH_SIZE, IMAGE_SIZE, MODEL_FILE, REPORTS_DIR, SEED, load_split
from download_leaf_check import read_list

LEAF_CHECK_FILE = MODEL_FILE.parent / "leaf_check.npz"
REPORT_FILE = REPORTS_DIR / "leaf_check.txt"
THRESHOLD = 0.5  # the same value as LEAF_THRESHOLD in backend/config.py
TRAIN_LEAVES = 2000  # about as many as the photos that must be rejected


def load_image(path):
    with Image.open(path) as image:
        image = ImageOps.exif_transpose(image).convert("RGB")
        return tf.image.resize(np.asarray(image), IMAGE_SIZE, antialias=True).numpy()


def make_plain_images(count):
    """Plain colours and random dots: pictures without any object."""
    rng = np.random.default_rng(SEED)
    images = []
    for number in range(count):
        if number % 2:
            image = rng.integers(0, 256, (*IMAGE_SIZE, 3))
        else:
            image = np.full((*IMAGE_SIZE, 3), rng.integers(0, 256, 3))
        images.append(image.astype("float32"))
    return images


def main():
    model = keras.models.load_model(MODEL_FILE)
    pooling = next(layer for layer in model.layers
                   if isinstance(layer, keras.layers.GlobalAveragePooling2D))
    feature_model = keras.Model(model.input, pooling.output)

    def run(images):
        """Return the 1,280 features of each image."""
        return np.concatenate([
            feature_model.predict_on_batch(np.stack(images[start:start + BATCH_SIZE]))
            for start in range(0, len(images), BATCH_SIZE)])

    def run_files(paths):
        # Work in parts, so thousands of photos are never in memory together.
        parts = []
        with ThreadPoolExecutor() as pool:
            for start in range(0, len(paths), 256):
                parts.append(run(list(pool.map(load_image, paths[start:start + 256]))))
        return np.concatenate(parts)

    photos = read_list()

    def paths_of(group, split):
        return [row["path"] for row in photos
                if row["group"] == group and row["split"] == split]

    # --- Training ---
    leaf_paths, _ = load_split("train")
    leaves = random.Random(SEED).sample(leaf_paths, TRAIN_LEAVES)
    accept = run_files(leaves + paths_of("garden_leaf", "train"))
    reject = run_files(paths_of("object", "train") + paths_of("other_plant", "train"))
    plain = run(make_plain_images(60))

    x = np.concatenate([accept, reject, plain])
    y = np.array([1] * len(accept) + [0] * (len(reject) + len(plain)))
    scaler = StandardScaler().fit(x)
    # A small C keeps the classifier simple, which reduces overfitting.
    classifier = LogisticRegression(C=0.001, class_weight="balanced", max_iter=2000)
    classifier.fit(scaler.transform(x), y)

    # Include the scaling in the weights. The web application then needs only
    # score = sigmoid(features x weights + bias), without scikit-learn.
    weights = classifier.coef_[0] / scaler.scale_
    bias = classifier.intercept_[0] - (scaler.mean_ * weights).sum()
    np.savez(LEAF_CHECK_FILE, weights=weights.astype("float32"), bias=np.float32(bias))

    # --- Testing on photos that were not used above. The objects are other
    # kinds of things, and the other plants are other species. ---
    test_paths, _ = load_split("test")
    groups = [
        ("Supported leaves (PlantVillage)", True, test_paths),
        ("Supported leaves (garden photos)", True, paths_of("garden_leaf", "test")),
        ("Objects and animals", False, paths_of("object", "test")),
        ("Everyday photos", False, paths_of("everyday_photo", "test")),
        ("Leaves of other plants", False, paths_of("other_plant", "test")),
    ]
    lines = ["Leaf check on unseen test photos", "",
             f"{'':34}{'Photos':>7}{'Should':>9}{'Correct':>9}"]
    for name, should_accept, paths in groups:
        scores = 1 / (1 + np.exp(-(run_files(paths) @ weights + bias)))
        correct = ((scores >= THRESHOLD) == should_accept).mean()
        action = "accept" if should_accept else "reject"
        lines.append(f"{name:34}{len(paths):>7}{action:>9}{correct:>9.1%}")

    report = "\n".join(lines) + "\n"
    REPORT_FILE.write_text(report, encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()

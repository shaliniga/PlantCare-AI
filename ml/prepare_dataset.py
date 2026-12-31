"""Clean the images and divide them into training, validation and test sets.

Run after download_dataset.py:  python ml/prepare_dataset.py

The images stay where they are. The result is splits.csv, a list that says
which set each image belongs to. train.py and evaluate.py read that list.

Why not simply shuffle the images? PlantVillage contains several photos of the
same leaf. If one is used for training and another for testing, the model is
tested on a leaf it has already seen and the score looks better than it is.
So we divide the leaves, not the photos.
"""
import csv
import hashlib
import json
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

from PIL import Image

from classes import CLASS_NAMES

ML_DIR = Path(__file__).resolve().parent
SOURCE = ML_DIR / "dataset" / "PlantVillage-Dataset"
IMAGE_DIR = SOURCE / "raw" / "color"
SPLITS_FILE = ML_DIR / "splits.csv"

SEED = 42  # the same seed always produces the same split
VALIDATION_SHARE = 0.15
TEST_SHARE = 0.15  # the remaining 70% is for training
EXTENSIONS = {".jpg", ".jpeg", ".png"}

# In this photo series the dataset's leaf records are unreliable: neighbouring
# photos with different leaf numbers often show the same leaf.
UNRELIABLE_SERIES = "UF.GRC_BS_Lab"


def find_leaf(filename, class_name, leaf_map):
    """Return an ID for the leaf in a photo, or None if it is unknown.

    A file name looks like "<random id>___RS_HL 1864.JPG".
    """
    photo_name = filename.split("___", 1)[-1].rsplit(".", 1)[0]
    if photo_name.startswith(UNRELIABLE_SERIES):
        return None

    # 1. The dataset's own leaf records, for example "Potato___healthy:::16.0".
    for leaf in leaf_map.get(photo_name.strip().lower(), []):
        if leaf.split(":::")[0].lower() == class_name.lower():
            return leaf

    # 2. Names that contain the leaf number: "GH_HL Leaf 259.1" is photo 1 of
    #    leaf 259, and "GHLB Leaf 2.1 Day 16" is leaf 2 on day 16.
    match = re.match(r"GH\w* Leaf (\d+)", photo_name)
    # Four-digit numbers are camera counters, not leaf numbers.
    if match and len(match[1]) < 4:
        return f"{class_name}:::name-{match[1]}"

    return None


def is_mislabelled(filename, class_name):
    """Find healthy leaves stored in a disease folder.

    "HL" in a photo name means "healthy leaf". PlantVillage has two such
    photos in Tomato___Late_blight; other photos of the same two leaves are
    in Tomato___healthy.
    """
    photo_name = filename.split("___", 1)[-1]
    return "_HL " in photo_name and not class_name.endswith("healthy")


def load_images():
    """List all usable images and leave out unusable ones."""
    leaf_map = json.loads((SOURCE / "leaf-map.json").read_text(encoding="utf-8"))
    leaf_map = {name.lower(): leaves for name, leaves in leaf_map.items()}

    copies = defaultdict(list)  # file content -> images with that content
    damaged = mislabelled = 0
    for class_name in CLASS_NAMES:
        # Sorting by name makes the result the same on every computer.
        for filename in sorted(path.name for path in (IMAGE_DIR / class_name).iterdir()):
            path = IMAGE_DIR / class_name / filename
            if path.suffix.lower() not in EXTENSIONS:
                continue
            if is_mislabelled(filename, class_name):
                print(f"Wrong label, left out: {class_name}/{filename}")
                mislabelled += 1
                continue
            try:
                with Image.open(path) as image:
                    image.load()
            except Exception:
                print(f"Damaged image left out: {path.name}")
                damaged += 1
                continue
            copies[hashlib.sha256(path.read_bytes()).hexdigest()].append({
                "path": f"{class_name}/{filename}",
                "class_name": class_name,
                "leaf": find_leaf(filename, class_name, leaf_map),
            })

    images, duplicates, conflicts = [], 0, 0
    for same in copies.values():
        if len({image["class_name"] for image in same}) > 1:
            conflicts += len(same)  # same photo, different labels: trust neither
            continue
        images.append(same[0])
        duplicates += len(same) - 1
    print(f"Left out: {mislabelled} mislabelled, {damaged} damaged, "
          f"{duplicates} duplicate, {conflicts} with conflicting labels")
    return images


def assign_splits(images):
    """Give every image a split, keeping all photos of one leaf together."""
    for class_number, class_name in enumerate(CLASS_NAMES):
        class_images = [image for image in images if image["class_name"] == class_name]

        leaves = defaultdict(list)
        for image in class_images:
            image["split"] = "train"  # default, and final for unknown leaves
            if image["leaf"]:
                leaves[image["leaf"]].append(image)

        order = sorted(leaves)
        random.Random(SEED + class_number).shuffle(order)

        # Move whole leaves until each set has its share of this class.
        for split, share in (("test", TEST_SHARE), ("validation", VALIDATION_SHARE)):
            needed = round(len(class_images) * share)
            while needed > 0 and order:
                photos = leaves[order.pop()]
                for image in photos:
                    image["split"] = split
                needed -= len(photos)


def check_splits(images):
    """Stop if a leaf or an image is in more than one set."""
    splits_of_leaf = defaultdict(set)
    for image in images:
        if image["leaf"]:
            splits_of_leaf[image["leaf"]].add(image["split"])
        elif image["split"] != "train":
            raise ValueError(f"Unknown leaf outside training: {image['path']}")
    if any(len(splits) > 1 for splits in splits_of_leaf.values()):
        raise ValueError("The same leaf is in more than one split")
    if len({image["path"] for image in images}) != len(images):
        raise ValueError("An image is listed twice")


def main():
    if not (SOURCE / "leaf-map.json").is_file():
        sys.exit("Dataset not found. Run python ml/download_dataset.py first.")

    images = load_images()
    assign_splits(images)
    check_splits(images)

    with SPLITS_FILE.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=["path", "class_name", "leaf", "split"])
        writer.writeheader()
        writer.writerows(images)

    counts = Counter((image["class_name"], image["split"]) for image in images)
    print(f"\n{'Class':32}{'Train':>7}{'Valid.':>8}{'Test':>7}")
    for name in CLASS_NAMES:
        print(f"{name:32}{counts[name, 'train']:7}{counts[name, 'validation']:8}{counts[name, 'test']:7}")
    totals = Counter(image["split"] for image in images)
    print(f"{'Total':32}{totals['train']:7}{totals['validation']:8}{totals['test']:7}")
    print(f"{'Share':32}" + "".join(
        f"{totals[split] / len(images):{width}.1%}"
        for split, width in (("train", 7), ("validation", 8), ("test", 7))))
    print(f"\nSaved {SPLITS_FILE}")


if __name__ == "__main__":
    main()

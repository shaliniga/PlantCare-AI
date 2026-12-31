"""Tests for the dataset split. They use small generated images."""
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import pytest
from PIL import Image

ML_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ML_DIR))

import prepare_dataset as prepare  # noqa: E402
from classes import CLASS_NAMES  # noqa: E402

LATE = "Tomato___Late_blight"


def test_find_leaf():
    leaf_map = {"rs_hl 1864": ["Potato___healthy:::16.0", "Tomato___healthy:::9.0"]}
    find = prepare.find_leaf
    assert find("id___RS_HL 1864.JPG", "Potato___healthy", leaf_map) == "Potato___healthy:::16.0"
    # Two photos, and two days, of one leaf get the same ID.
    assert find("a___GHLB Leaf 2.1 Day 16.JPG", LATE, {}) == find("b___GHLB2 Leaf 2.JPG", LATE, {})
    assert find("a___GH_HL Leaf 25.JPG", LATE, {}) != find("a___GH_HL Leaf 259.1.JPG", LATE, {})
    # Camera counters and other names do not identify a leaf.
    assert find("a___GHLB2 Leaf 8556.JPG", LATE, {}) is None
    assert find("a___CG1.jpg", LATE, {}) is None
    # Records of the unreliable series are ignored.
    records = {"uf.grc_bs_lab leaf 1054": ["Tomato___Bacterial_spot:::3.0"]}
    assert find("a___UF.GRC_BS_Lab Leaf 1054.JPG", "Tomato___Bacterial_spot", records) is None


def test_healthy_photo_in_disease_folder_is_mislabelled():
    assert prepare.is_mislabelled("a___GH_HL Leaf 170.JPG", LATE)
    assert not prepare.is_mislabelled("a___GH_HL Leaf 170.1.JPG", "Tomato___healthy")
    assert not prepare.is_mislabelled("a___GHLB2 Leaf 8556.JPG", LATE)


@pytest.fixture
def small_dataset(tmp_path, monkeypatch):
    """40 leaves with 3 photos each per class, plus some special cases."""
    source = tmp_path / "source"
    shade = 0
    for class_name in CLASS_NAMES:
        folder = source / "raw" / "color" / class_name
        folder.mkdir(parents=True)
        for leaf in range(40):
            for photo in range(3):
                shade += 1  # a different colour makes every file unique
                Image.new("RGB", (4, 4), (shade % 256, shade // 256, 0)).save(
                    folder / f"x___GHLB Leaf {leaf}.{photo}.png")
    first, second = (source / "raw" / "color" / name for name in CLASS_NAMES[:2])
    original = (first / "x___GHLB Leaf 0.0.png").read_bytes()
    (first / "y___copy.png").write_bytes(original)
    conflict = (first / "x___GHLB Leaf 1.0.png").read_bytes()
    (second / "y___conflict.png").write_bytes(conflict)
    (first / "y___broken.png").write_bytes(b"not an image")
    Image.new("RGB", (4, 4), "white").save(first / "y___GHLB2 Leaf 8556.png")
    (source / "leaf-map.json").write_text(json.dumps({}))

    monkeypatch.setattr(prepare, "SOURCE", source)
    monkeypatch.setattr(prepare, "IMAGE_DIR", source / "raw" / "color")
    monkeypatch.setattr(prepare, "SPLITS_FILE", tmp_path / "splits.csv")


def test_split_is_clean_and_repeatable(small_dataset):
    images = prepare.load_images()
    prepare.assign_splits(images)
    prepare.check_splits(images)
    paths = [image["path"] for image in images]

    # 1200 photos, minus one photo with conflicting labels, plus one unknown leaf.
    assert len(images) == 1200
    assert not any("copy" in p or "broken" in p or "conflict" in p for p in paths)
    unknown = [image for image in images if image["leaf"] is None]
    assert [image["split"] for image in unknown] == ["train"]

    leaves = defaultdict(set)
    for image in images:
        leaves[image["leaf"]].add(image["split"])
    assert all(len(splits) == 1 for splits in leaves.values())
    counts = Counter((image["class_name"], image["split"]) for image in images)
    for name in CLASS_NAMES:
        assert counts[name, "test"] == pytest.approx(18, abs=2)
        assert counts[name, "validation"] == pytest.approx(18, abs=2)

    again = prepare.load_images()
    prepare.assign_splits(again)
    assert again == images


def test_check_splits_detects_leakage():
    leaked = [{"path": "a", "leaf": "1", "split": "train"},
              {"path": "b", "leaf": "1", "split": "test"}]
    with pytest.raises(ValueError):
        prepare.check_splits(leaked)


def test_frontend_uses_the_same_class_names():
    text = (ML_DIR.parent / "frontend" / "src" / "data" / "classes.js").read_text(encoding="utf-8")
    assert sorted(re.findall(r"className: '([^']+)'", text)) == sorted(CLASS_NAMES)

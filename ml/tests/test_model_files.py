"""The label file must match the class order used for training."""
import json
import sys
from pathlib import Path

import pytest

ML_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ML_DIR))

from classes import CLASS_NAMES  # noqa: E402

LABELS_FILE = ML_DIR / "models" / "class_labels.json"


@pytest.mark.skipif(not LABELS_FILE.exists(), reason="the model is not trained yet")
def test_label_file_matches_class_order():
    labels = json.loads(LABELS_FILE.read_text(encoding="utf-8"))
    assert [labels[str(number)] for number in range(len(labels))] == CLASS_NAMES

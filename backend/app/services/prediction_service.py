"""Loads the trained model and predicts the disease in a leaf image.

Every image goes through two steps:
1. Leaf check: is this a leaf of a supported plant? If not, stop.
2. Disease model: which of the 10 classes is it?
"""
import json
import os
import threading

import numpy as np
from flask import current_app

from app.responses import ApiError
from app.services import disease_service

IMAGE_SIZE = (224, 224)

# The loaded model stays in memory, because loading takes several seconds.
_loaded = {}  # model path -> (model, class names, leaf check)
_lock = threading.Lock()


def get_status():
    """Tell the frontend whether the model files are present."""
    model_path = current_app.config["MODEL_PATH"]
    files_found = all(
        current_app.config[name].is_file()
        for name in ("MODEL_PATH", "LABELS_PATH", "LEAF_CHECK_PATH"))
    return {"ready": files_found, "loaded": model_path in _loaded}


def _load_model(model_path, labels_path, leaf_check_path):
    # TensorFlow is imported here, not at the top, so the website starts
    # quickly and its other pages work even if TensorFlow has a problem.
    #
    # oneDNN is a TensorFlow speed optimisation, but it can make predicting a
    # single image much slower: 1000 ms instead of 13 ms on our test laptop.
    # This setting only works before TensorFlow is imported.
    os.environ.setdefault("TF_ENABLE_ONEDNN_OPTS", "0")
    import keras

    labels = json.loads(labels_path.read_text(encoding="utf-8"))
    class_names = [labels[str(number)] for number in range(len(labels))]
    model = keras.models.load_model(model_path)

    # A wrong mapping would give wrong disease names without any error.
    if model.output_shape[-1] != len(class_names):
        raise ValueError("The model and class_labels.json have different class counts")
    for name in class_names:
        if disease_service.get_by_class_name(name) is None:
            raise ValueError(f"{name} is missing from diseases.json")

    # MobileNetV2 describes an image with 1,280 numbers (features) before the
    # last layer names a disease. The leaf check uses the same numbers, so one
    # run of the model gives us both answers.
    pooling = next(layer for layer in model.layers
                   if isinstance(layer, keras.layers.GlobalAveragePooling2D))
    model = keras.Model(model.input, [pooling.output, model.output])
    with np.load(leaf_check_path) as file:
        leaf_check = (file["weights"], float(file["bias"]))
    if leaf_check[0].shape != (pooling.output.shape[-1],):
        raise ValueError("leaf_check.npz does not fit the model")
    return model, class_names, leaf_check


def _get_model():
    """Return the model, loading it the first time it is needed."""
    model_path = current_app.config["MODEL_PATH"]
    # The lock stops two simultaneous requests from loading the model twice.
    with _lock:
        if model_path not in _loaded:
            if not get_status()["ready"]:
                raise ApiError(
                    503, "MODEL_UNAVAILABLE",
                    "Detection is not available because the trained model was not found.",
                )
            try:
                _loaded[model_path] = _load_model(
                    model_path,
                    current_app.config["LABELS_PATH"],
                    current_app.config["LEAF_CHECK_PATH"],
                )
            except Exception as exc:
                current_app.logger.error("The model could not be loaded", exc_info=exc)
                raise ApiError(
                    503, "MODEL_UNAVAILABLE",
                    "Detection is not available because the model could not be loaded.",
                ) from exc
        return _loaded[model_path]


def _run_model(model, leaf_check, image):
    """Prepare the image exactly as in ml/data.py and run the model.

    Returns the leaf score (0 to 1) and the probability of each class.
    """
    import tensorflow as tf

    pixels = tf.image.resize(np.asarray(image), IMAGE_SIZE, antialias=True)
    # The model itself changes 0...255 to the -1...1 that MobileNetV2 expects.
    # The lock runs one prediction at a time.
    with _lock:
        features, probabilities = model.predict_on_batch(pixels[tf.newaxis])
    weights, bias = leaf_check
    leaf_score = 1 / (1 + np.exp(-(features[0] @ weights + bias)))  # sigmoid
    return float(leaf_score), probabilities[0]


def predict(image):
    """Return the most likely class, or no class if the result is not reliable."""
    model, class_names, leaf_check = _get_model()
    leaf_score, probabilities = _run_model(model, leaf_check, image)
    threshold = current_app.config["CONFIDENCE_THRESHOLD"]

    if leaf_score < current_app.config["LEAF_THRESHOLD"]:
        # The disease confidence means nothing here, so it is not returned.
        return {
            "supported_leaf": False,
            "uncertain": True,
            "confidence": None,
            "threshold": threshold,
            "prediction": None,
        }

    best = int(probabilities.argmax())
    confidence = float(probabilities[best])

    result = {
        "supported_leaf": True,
        "uncertain": confidence < threshold,
        "confidence": round(confidence, 4),
        "threshold": threshold,
        "prediction": None,
    }
    # An uncertain answer is not named, so it cannot be mistaken for a result.
    if not result["uncertain"]:
        result["prediction"] = disease_service.get_by_class_name(class_names[best])
    return result

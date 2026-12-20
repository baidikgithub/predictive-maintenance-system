"""Load the saved model once and serve predictions to the API."""
from __future__ import annotations

import logging
import threading
from pathlib import Path
from typing import Iterable, Mapping

import joblib
import pandas as pd

from ml.config import NO_FAILURE
from ml.features import features_from_history

logger = logging.getLogger(__name__)


class ModelNotLoadedError(RuntimeError):
    """Raised when a prediction is requested but no trained model is available."""


class Predictor:
    def __init__(self, model_path: str | Path):
        self.model_path = Path(model_path)
        self._bundle: dict | None = None
        self._lock = threading.Lock()

    def load(self) -> bool:
        """(Re)load the model from disk. Returns False if the file does not exist."""
        if not self.model_path.exists():
            logger.warning("No model found at %s. Train one with `python -m ml.train`.", self.model_path)
            self._bundle = None
            return False
        bundle = joblib.load(self.model_path)
        with self._lock:
            self._bundle = bundle
        logger.info("Loaded model %s (version %s)", bundle["model_name"], bundle["version"])
        return True

    @property
    def is_loaded(self) -> bool:
        return self._bundle is not None

    @property
    def version(self) -> str | None:
        return self._bundle["version"] if self._bundle else None

    def info(self) -> dict:
        b = self._bundle
        if b is None:
            return {"loaded": False, "path": str(self.model_path)}
        return {
            "loaded": True,
            "path": str(self.model_path),
            "model_name": b["model_name"],
            "version": b["version"],
            "trained_at": b["trained_at"],
            "classes": b["classes"],
            "feature_columns": b["feature_columns"] + b["categorical_columns"],
            "metrics": b.get("metrics", {}),
        }

    def _require(self) -> dict:
        if self._bundle is None:
            raise ModelNotLoadedError(
                f"No trained model loaded (expected at {self.model_path}). Run `python -m ml.train`."
            )
        return self._bundle

    def predict_frame(self, features: pd.DataFrame) -> list[dict]:
        """Predict for rows that already contain engineered features."""
        bundle = self._require()
        cols = bundle["feature_columns"] + bundle["categorical_columns"]
        proba = bundle["pipeline"].predict_proba(features[cols])
        classes = bundle["classes"]
        none_idx = classes.index(NO_FAILURE)
        failure_idx = [i for i in range(len(classes)) if i != none_idx]

        results = []
        for row in proba:
            likely = max(failure_idx, key=lambda i: row[i])
            results.append({
                "failure_probability": round(float(1 - row[none_idx]), 4),
                "most_likely_failure": classes[likely],
                "predicted_class": classes[int(row.argmax())],
                "class_probabilities": {c: round(float(p), 4) for c, p in zip(classes, row)},
                "model_version": bundle["version"],
            })
        return results

    def predict_from_history(self, machine_type: str, readings: Iterable[Mapping[str, float]]) -> dict:
        """Predict from a machine's latest readings (oldest first; the last one is the current reading)."""
        return self.predict_frame(features_from_history(machine_type, readings))[0]

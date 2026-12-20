"""Tests for feature engineering and model inference."""
import numpy as np
import pytest

from ml.config import CLASSES, FEATURE_COLUMNS, ROLLING_WINDOW
from ml.features import features_from_history
from ml.predictor import ModelNotLoadedError, Predictor
from ml.synthetic import MachineSimulator


def _window(machine_type, failure=None, progress=0.0, seed=0):
    sim = MachineSimulator(machine_type, np.random.default_rng(seed), failure_rate=0)
    if failure:
        sim.start_degradation(failure, duration=60, progress=progress)
    return [sim.step()[0] for _ in range(ROLLING_WINDOW)]


def test_features_from_history_pads_short_history():
    row = features_from_history("CNC Mill", [_window("CNC Mill")[0]])
    assert len(row) == 1
    assert set(FEATURE_COLUMNS) <= set(row.columns)
    assert row["temperature_roll_std"].iloc[0] == 0


def test_prediction_shape(predictor):
    result = predictor.predict_from_history("Centrifugal Pump", _window("Centrifugal Pump"))
    assert 0 <= result["failure_probability"] <= 1
    assert set(result["class_probabilities"]) == set(CLASSES)
    assert sum(result["class_probabilities"].values()) == pytest.approx(1, abs=1e-3)
    assert result["most_likely_failure"] != "none"


@pytest.mark.parametrize("failure", ["overheating", "bearing_failure", "pressure_failure", "electrical_failure"])
def test_degrading_machine_scores_higher_than_healthy(predictor, failure):
    healthy = predictor.predict_from_history("CNC Mill", _window("CNC Mill", seed=3))
    failing = predictor.predict_from_history("CNC Mill", _window("CNC Mill", failure, progress=0.85, seed=3))
    assert failing["failure_probability"] > healthy["failure_probability"]
    assert failing["failure_probability"] > 0.5


def test_unloaded_model_raises(tmp_path):
    p = Predictor(tmp_path / "missing.joblib")
    assert p.load() is False
    with pytest.raises(ModelNotLoadedError):
        p.predict_from_history("CNC Mill", _window("CNC Mill"))

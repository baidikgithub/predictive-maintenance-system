"""ML settings: feature list, target column, model paths, hyperparameters."""
from pathlib import Path

ML_DIR = Path(__file__).resolve().parent
DATA_DIR = ML_DIR / "data"
RAW_DATA_PATH = DATA_DIR / "raw" / "sensor_data.csv"
PROCESSED_DATA_PATH = DATA_DIR / "processed" / "features.csv"
ARTIFACTS_DIR = ML_DIR / "artifacts"
MODEL_PATH = ARTIFACTS_DIR / "model.joblib"
REPORTS_DIR = ML_DIR / "reports"

# Raw sensor channels recorded for every machine.
SENSOR_COLUMNS = ["temperature", "vibration", "pressure", "voltage", "rotational_speed"]

SENSOR_UNITS = {
    "temperature": "°C",
    "vibration": "mm/s",
    "pressure": "bar",
    "voltage": "V",
    "rotational_speed": "rpm",
}

# Physically plausible ranges, used for cleaning and request validation.
SENSOR_LIMITS = {
    "temperature": (-20.0, 200.0),
    "vibration": (0.0, 50.0),
    "pressure": (0.0, 25.0),
    "voltage": (0.0, 480.0),
    "rotational_speed": (0.0, 6000.0),
}

# Target: which failure (if any) will happen within the prediction horizon.
TARGET_COLUMN = "failure_type"
NO_FAILURE = "none"
FAILURE_TYPES = ["overheating", "bearing_failure", "pressure_failure", "electrical_failure"]
CLASSES = [NO_FAILURE, *FAILURE_TYPES]
PREDICTION_HORIZON_HOURS = 24

# Feature engineering.
ROLLING_WINDOW = 6  # number of consecutive readings used for rolling statistics
CATEGORICAL_COLUMNS = ["machine_type"]
FEATURE_COLUMNS = [
    *SENSOR_COLUMNS,
    *[f"{c}_roll_mean" for c in SENSOR_COLUMNS],
    *[f"{c}_roll_std" for c in SENSOR_COLUMNS],
    *[f"{c}_delta" for c in SENSOR_COLUMNS],
]

RANDOM_STATE = 42
TEST_SIZE = 0.25

RANDOM_FOREST_PARAMS = {
    "n_estimators": 150,
    "max_depth": 18,
    "min_samples_leaf": 3,
    "class_weight": "balanced_subsample",
    "n_jobs": -1,
    "random_state": RANDOM_STATE,
}

HIST_GB_PARAMS = {
    "max_iter": 300,
    "learning_rate": 0.08,
    "class_weight": "balanced",
    "random_state": RANDOM_STATE,
}

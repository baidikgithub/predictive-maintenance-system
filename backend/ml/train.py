"""Train failure classifiers, pick the best, save it to ml/artifacts/.

Run from the backend folder:
    python -m ml.train              # generates synthetic data if none exists
    python -m ml.train --data path/to/your.csv
    python -m ml.train --quick      # smaller models, for a fast check
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path

import joblib
import pandas as pd
from sklearn.base import clone
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from ml.config import (
    CATEGORICAL_COLUMNS,
    FEATURE_COLUMNS,
    HIST_GB_PARAMS,
    MODEL_PATH,
    PROCESSED_DATA_PATH,
    RANDOM_FOREST_PARAMS,
    RANDOM_STATE,
    RAW_DATA_PATH,
    REPORTS_DIR,
    ROLLING_WINDOW,
    TARGET_COLUMN,
    TEST_SIZE,
)
from ml.evaluate import evaluate_model, print_summary, save_report
from ml.features import build_features
from ml.preprocessing import clean, load_raw
from ml.synthetic import generate_dataset


def make_pipeline(classifier) -> Pipeline:
    preprocess = ColumnTransformer([
        ("num", StandardScaler(), FEATURE_COLUMNS),
        ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), CATEGORICAL_COLUMNS),
    ])
    return Pipeline([("preprocess", preprocess), ("classifier", classifier)])


def candidate_models(quick: bool = False) -> dict[str, Pipeline]:
    rf = dict(RANDOM_FOREST_PARAMS)
    gb = dict(HIST_GB_PARAMS)
    if quick:
        rf["n_estimators"] = 40
        gb["max_iter"] = 60
    return {
        "random_forest": make_pipeline(RandomForestClassifier(**rf)),
        "hist_gradient_boosting": make_pipeline(HistGradientBoostingClassifier(**gb)),
    }


def train_models(raw_df: pd.DataFrame, quick: bool = False, verbose: bool = True) -> tuple[dict, dict]:
    """Train and compare candidates. Returns (model bundle, report)."""
    df = build_features(clean(raw_df))
    X = df[FEATURE_COLUMNS + CATEGORICAL_COLUMNS]
    y = df[TARGET_COLUMN]

    # Split by machine so no machine appears in both train and validation sets.
    splitter = GroupShuffleSplit(n_splits=1, test_size=TEST_SIZE, random_state=RANDOM_STATE)
    train_idx, val_idx = next(splitter.split(X, y, groups=df["machine_id"]))

    if verbose:
        print(f"Training on {len(train_idx):,} rows, validating on {len(val_idx):,} rows")
        print("Class balance:", y.value_counts().to_dict())

    results = {}
    for name, pipeline in candidate_models(quick).items():
        pipeline.fit(X.iloc[train_idx], y.iloc[train_idx])
        metrics = evaluate_model(pipeline, X.iloc[val_idx], y.iloc[val_idx])
        results[name] = {"pipeline": pipeline, "metrics": metrics}
        if verbose:
            print_summary(name, metrics)

    best_name = max(results, key=lambda n: results[n]["metrics"]["macro_f1"])
    if verbose:
        print(f"Best model: {best_name} — refitting on all data")

    final = clone(results[best_name]["pipeline"]).fit(X, y)
    now = datetime.now(timezone.utc)
    bundle = {
        "pipeline": final,
        "model_name": best_name,
        "version": now.strftime("%Y%m%d%H%M%S"),
        "trained_at": now.isoformat(),
        "feature_columns": FEATURE_COLUMNS,
        "categorical_columns": CATEGORICAL_COLUMNS,
        "classes": [str(c) for c in final.classes_],
        "rolling_window": ROLLING_WINDOW,
        "metrics": {k: v for k, v in results[best_name]["metrics"].items() if k != "per_class"},
    }
    report = {
        "best_model": best_name,
        "trained_at": bundle["trained_at"],
        "n_rows": int(len(df)),
        "n_machines": int(df["machine_id"].nunique()),
        "candidates": {n: r["metrics"] for n, r in results.items()},
    }
    return bundle, report


def main() -> None:
    parser = argparse.ArgumentParser(description="Train the predictive maintenance model")
    parser.add_argument("--data", default=str(RAW_DATA_PATH), help="CSV of raw sensor readings")
    parser.add_argument("--output", default=str(MODEL_PATH))
    parser.add_argument("--quick", action="store_true", help="smaller models for a fast run")
    args = parser.parse_args()

    data_path = Path(args.data)
    if not data_path.exists():
        print(f"No data at {data_path}; generating a synthetic dataset...")
        data_path.parent.mkdir(parents=True, exist_ok=True)
        generate_dataset().to_csv(data_path, index=False)

    raw = load_raw(data_path)
    print(f"Loaded {len(raw):,} readings from {data_path}")
    bundle, report = train_models(raw, quick=args.quick)

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(bundle, output, compress=3)
    print(f"Saved model to {output}")
    print("Report:", save_report(report, REPORTS_DIR / "training_report.json"))

    PROCESSED_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    build_features(clean(raw)).to_csv(PROCESSED_DATA_PATH, index=False)


if __name__ == "__main__":
    main()

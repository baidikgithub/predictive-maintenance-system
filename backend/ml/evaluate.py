"""Metrics: precision, recall, F1, ROC-AUC, confusion matrix; write report to ml/reports/.

Run on a saved model: python -m ml.evaluate --data ml/data/raw/sensor_data.csv
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)

from ml.config import MODEL_PATH, NO_FAILURE, RAW_DATA_PATH, REPORTS_DIR, TARGET_COLUMN


def evaluate_model(pipeline, X: pd.DataFrame, y: pd.Series) -> dict:
    classes = list(pipeline.classes_)
    y_pred = pipeline.predict(X)
    proba = pipeline.predict_proba(X)

    # Binary view: will the machine fail (any type) within the horizon?
    failure_proba = 1 - proba[:, classes.index(NO_FAILURE)]
    y_true_bin = (y != NO_FAILURE).astype(int).to_numpy()
    y_pred_bin = (failure_proba >= 0.5).astype(int)
    roc_auc = float(roc_auc_score(y_true_bin, failure_proba)) if len(np.unique(y_true_bin)) > 1 else None

    return {
        "n_samples": int(len(y)),
        "accuracy": round(float(accuracy_score(y, y_pred)), 4),
        "macro_f1": round(float(f1_score(y, y_pred, average="macro", zero_division=0)), 4),
        "weighted_f1": round(float(f1_score(y, y_pred, average="weighted", zero_division=0)), 4),
        "binary_failure": {
            "roc_auc": round(roc_auc, 4) if roc_auc is not None else None,
            "precision": round(float(precision_score(y_true_bin, y_pred_bin, zero_division=0)), 4),
            "recall": round(float(recall_score(y_true_bin, y_pred_bin, zero_division=0)), 4),
            "f1": round(float(f1_score(y_true_bin, y_pred_bin, zero_division=0)), 4),
        },
        "per_class": classification_report(y, y_pred, labels=classes, output_dict=True, zero_division=0),
        "confusion_matrix": {
            "labels": classes,
            "matrix": confusion_matrix(y, y_pred, labels=classes).tolist(),
        },
    }


def save_report(report: dict, path: str | Path) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2, default=str))
    return path


def print_summary(name: str, metrics: dict) -> None:
    b = metrics["binary_failure"]
    print(f"  {name:<24} macro-F1={metrics['macro_f1']:.3f}  accuracy={metrics['accuracy']:.3f}  "
          f"failure ROC-AUC={b['roc_auc']}  precision={b['precision']:.3f}  recall={b['recall']:.3f}")


def main() -> None:
    from ml.features import build_features
    from ml.preprocessing import clean, load_raw

    parser = argparse.ArgumentParser(description="Evaluate the saved model on a dataset")
    parser.add_argument("--data", default=str(RAW_DATA_PATH))
    parser.add_argument("--model", default=str(MODEL_PATH))
    args = parser.parse_args()

    bundle = joblib.load(args.model)
    df = build_features(clean(load_raw(args.data)))
    X = df[bundle["feature_columns"] + bundle["categorical_columns"]]
    metrics = evaluate_model(bundle["pipeline"], X, df[TARGET_COLUMN])
    print_summary(bundle["model_name"], metrics)
    print("Report:", save_report(metrics, REPORTS_DIR / "evaluation_report.json"))


if __name__ == "__main__":
    main()

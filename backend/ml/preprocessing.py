"""Load raw CSVs, clean missing values/outliers, and validate columns."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from ml.config import NO_FAILURE, SENSOR_COLUMNS, SENSOR_LIMITS, TARGET_COLUMN

REQUIRED_COLUMNS = ["machine_id", "machine_type", "timestamp", *SENSOR_COLUMNS]


def load_raw(path: str | Path) -> pd.DataFrame:
    return pd.read_csv(path, parse_dates=["timestamp"])


def validate_columns(df: pd.DataFrame) -> None:
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Dataset is missing required columns: {missing}")


def clean(df: pd.DataFrame) -> pd.DataFrame:
    """Return a cleaned copy: deduplicated, sorted, gaps filled, values clipped."""
    validate_columns(df)
    df = df.copy()
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df = df.drop_duplicates(subset=["machine_id", "timestamp"])
    df = df.sort_values(["machine_id", "timestamp"]).reset_index(drop=True)

    for col in SENSOR_COLUMNS:
        df[col] = pd.to_numeric(df[col], errors="coerce")
        df[col] = df.groupby("machine_id")[col].transform(lambda s: s.ffill().bfill())
        lo, hi = SENSOR_LIMITS[col]
        df[col] = df[col].clip(lo, hi)

    df = df.dropna(subset=SENSOR_COLUMNS)
    if TARGET_COLUMN in df.columns:
        df[TARGET_COLUMN] = df[TARGET_COLUMN].fillna(NO_FAILURE)
    return df.reset_index(drop=True)

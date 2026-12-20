"""Feature engineering: rolling mean/std and rate of change per machine."""
from __future__ import annotations

from typing import Iterable, Mapping

import pandas as pd

from ml.config import ROLLING_WINDOW, SENSOR_COLUMNS


def build_features(df: pd.DataFrame, window: int = ROLLING_WINDOW) -> pd.DataFrame:
    """Add rolling features. Rows must contain machine_id, timestamp and the sensor columns.

    Extra columns (labels, ids) are kept, so callers can map rows back.
    """
    df = df.sort_values(["machine_id", "timestamp"]).reset_index(drop=True)
    grouped = df.groupby("machine_id", sort=False)
    for col in SENSOR_COLUMNS:
        g = grouped[col]
        df[f"{col}_roll_mean"] = g.transform(lambda s: s.rolling(window, min_periods=1).mean())
        df[f"{col}_roll_std"] = g.transform(lambda s: s.rolling(window, min_periods=1).std()).fillna(0.0)
        df[f"{col}_delta"] = g.transform(lambda s: (s - s.shift(window - 1)).fillna(s - s.iloc[0]))
    return df


def features_from_history(machine_type: str, readings: Iterable[Mapping[str, float]],
                          window: int = ROLLING_WINDOW) -> pd.DataFrame:
    """Build a single feature row from a machine's most recent readings (oldest first).

    If fewer than `window` readings are available, the oldest one is repeated so
    the rolling statistics describe a steady state rather than a series start.
    """
    readings = [{c: float(r[c]) for c in SENSOR_COLUMNS} for r in readings]
    if not readings:
        raise ValueError("At least one reading is required")
    readings = readings[-window:]
    readings = [readings[0]] * (window - len(readings)) + readings
    df = pd.DataFrame(readings)
    df["machine_id"] = 0
    df["machine_type"] = machine_type
    df["timestamp"] = range(len(df))
    return build_features(df, window).iloc[[-1]].reset_index(drop=True)

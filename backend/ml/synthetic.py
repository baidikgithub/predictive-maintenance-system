"""Synthetic sensor data generator with injected degradation patterns.

Each machine runs at a type-specific baseline with noise and a daily temperature
cycle. At random times a degradation episode starts: one failure mode slowly
pushes certain sensors away from normal until the machine fails, is repaired
(a few hours of downtime) and returns to normal. Readings within
PREDICTION_HORIZON_HOURS of a failure are labelled with that failure type.
"""
from __future__ import annotations

from datetime import datetime, timedelta

import numpy as np
import pandas as pd

from ml.config import (
    FAILURE_TYPES,
    NO_FAILURE,
    PREDICTION_HORIZON_HOURS,
    RANDOM_STATE,
    SENSOR_COLUMNS,
    SENSOR_LIMITS,
)

MACHINE_TYPES: dict[str, dict[str, float]] = {
    "CNC Mill": dict(temperature=68, vibration=2.8, pressure=6.0, voltage=400, rotational_speed=2400),
    "Hydraulic Press": dict(temperature=55, vibration=1.8, pressure=12.0, voltage=400, rotational_speed=1450),
    "Air Compressor": dict(temperature=80, vibration=3.2, pressure=8.0, voltage=230, rotational_speed=2950),
    "Conveyor Motor": dict(temperature=50, vibration=2.0, pressure=4.0, voltage=230, rotational_speed=1200),
    "Centrifugal Pump": dict(temperature=60, vibration=2.4, pressure=5.5, voltage=400, rotational_speed=1750),
}

# Relative noise (fraction of baseline) per sensor.
RELATIVE_NOISE = dict(temperature=0.015, vibration=0.05, pressure=0.02, voltage=0.008, rotational_speed=0.008)

# Fractional change at full degradation (progress = 1) for each failure mode.
DEGRADATION_EFFECTS: dict[str, dict[str, float]] = {
    "overheating": dict(temperature=0.45, vibration=0.20, rotational_speed=-0.04),
    "bearing_failure": dict(vibration=2.2, temperature=0.12, rotational_speed=-0.02),
    "pressure_failure": dict(pressure=-0.40, vibration=0.30, temperature=0.05),
    "electrical_failure": dict(voltage=-0.12, rotational_speed=-0.08, temperature=0.08),
}


class MachineSimulator:
    """Stateful hour-by-hour simulator for one machine."""

    def __init__(self, machine_type: str, rng: np.random.Generator, failure_rate: float = 1 / 400,
                 baseline: dict[str, float] | None = None, start_hour: int = 0):
        if machine_type not in MACHINE_TYPES:
            raise ValueError(f"Unknown machine type: {machine_type}")
        self.machine_type = machine_type
        self.rng = rng
        self.failure_rate = failure_rate
        self.allow_random_failures = True
        # Each physical machine deviates slightly from its type's nominal values.
        # A known baseline (e.g. from real history) can be passed in to continue a series smoothly.
        self.baseline = baseline or {k: v * rng.normal(1.0, 0.03) for k, v in MACHINE_TYPES[machine_type].items()}
        self.hour = start_hour  # hour of day drives the daily temperature cycle
        self.mode: str | None = None
        self.deg_duration = 0
        self.deg_elapsed = 0
        self.downtime = 0

    @property
    def hours_to_failure(self) -> int | None:
        return None if self.mode is None else self.deg_duration - self.deg_elapsed

    def start_degradation(self, failure_type: str | None = None, duration: int | None = None,
                          progress: float = 0.0) -> None:
        self.mode = failure_type or str(self.rng.choice(FAILURE_TYPES))
        self.deg_duration = duration or int(self.rng.integers(36, 73))
        self.deg_elapsed = int(progress * self.deg_duration)

    def step(self) -> tuple[dict[str, float], str, int | None] | None:
        """Advance one hour. Returns (values, label, hours_to_failure), or None while down for repair."""
        if self.downtime > 0:
            self.downtime -= 1
            self.hour += 1
            return None

        if self.mode is None and self.allow_random_failures and self.rng.random() < self.failure_rate:
            self.start_degradation()

        values = {}
        severity = 0.0
        if self.mode is not None:
            severity = (self.deg_elapsed / self.deg_duration) ** 2
        effects = DEGRADATION_EFFECTS.get(self.mode, {}) if self.mode else {}

        for col in SENSOR_COLUMNS:
            base = self.baseline[col]
            noise_scale = RELATIVE_NOISE[col]
            if self.mode == "electrical_failure" and col == "voltage":
                noise_scale *= 1 + 4 * severity  # unstable supply
            value = base * (1 + effects.get(col, 0.0) * severity)
            value += self.rng.normal(0, base * noise_scale)
            if col == "temperature":
                value += 2.0 * np.sin(2 * np.pi * (self.hour % 24) / 24)  # daily ambient cycle
            lo, hi = SENSOR_LIMITS[col]
            values[col] = float(np.clip(value, lo, hi))

        label, htf = NO_FAILURE, None
        if self.mode is not None:
            htf = self.deg_duration - self.deg_elapsed
            if htf <= PREDICTION_HORIZON_HOURS:
                label = self.mode
            self.deg_elapsed += 1
            if self.deg_elapsed > self.deg_duration:  # failure happened -> repair
                self.mode = None
                self.downtime = int(self.rng.integers(4, 12))

        self.hour += 1
        return values, label, htf


def generate_machine_series(
    machine_id: int | str,
    machine_type: str,
    start: datetime,
    hours: int,
    rng: np.random.Generator,
    failure_rate: float = 1 / 400,
    forced_failure: tuple[str, float] | None = None,
) -> pd.DataFrame:
    """Generate hourly readings for one machine.

    forced_failure=(failure_type, progress) makes the series end part-way through a
    degradation episode (progress in 0..1), which is useful for demo data.
    """
    sim = MachineSimulator(machine_type, rng, failure_rate, start_hour=start.hour)
    forced_start = None
    forced_duration = 60
    if forced_failure:
        forced_start = max(0, hours - int(forced_failure[1] * forced_duration))

    rows = []
    for h in range(hours):
        if forced_start is not None:
            if h >= forced_start - 100:
                sim.allow_random_failures = False
            if h == forced_start:
                sim.downtime = 0
                sim.start_degradation(forced_failure[0], forced_duration)
        out = sim.step()
        if out is None:
            continue
        values, label, htf = out
        rows.append({
            "machine_id": machine_id,
            "machine_type": machine_type,
            "timestamp": start + timedelta(hours=h),
            **values,
            "failure_type": label,
            "hours_to_failure": htf,
        })
    return pd.DataFrame(rows)


def generate_dataset(n_machines: int = 40, hours: int = 2000, seed: int = RANDOM_STATE,
                     failure_rate: float = 1 / 300) -> pd.DataFrame:
    """Generate a training dataset for a fleet of machines."""
    rng = np.random.default_rng(seed)
    types = list(MACHINE_TYPES)
    start = datetime(2025, 1, 1)
    frames = [
        generate_machine_series(i, types[i % len(types)], start, hours, rng, failure_rate)
        for i in range(n_machines)
    ]
    return pd.concat(frames, ignore_index=True)

"""Fill the database with machines, hourly readings, predictions and alerts.

By default the data comes from ml/data/raw/sensor_data.csv: every machine in the
CSV becomes a machine in the app, and its most recent readings are loaded. The
timestamps are shifted so the newest reading lands on the current hour (the
spacing between readings is unchanged), which keeps "last 24 h" views populated.

Run from backend/ after training the model:
    python -m scripts.seed_db                    # CSV, last 168 h per machine, if the database is empty
    python -m scripts.seed_db --reset            # wipe the database first
    python -m scripts.seed_db --hours 0          # load the whole CSV history
    python -m scripts.seed_db --keep-timestamps  # keep the CSV's original dates
    python -m scripts.seed_db --synthetic        # the old 10-machine generated demo instead
"""
import argparse
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
from sqlalchemy import func, insert, select

from app.core.config import settings
from app.db.init_db import init_db, reset_db
from app.db.session import SessionLocal
from app.models import Machine, Prediction, SensorReading
from app.services import alert_service
from app.services.prediction_service import interpret
from app.utils.helpers import utcnow
from ml.config import RAW_DATA_PATH, SENSOR_COLUMNS
from ml.features import build_features
from ml.predictor import Predictor
from ml.synthetic import generate_machine_series

# (name, type, location, forced end state) for --synthetic
DEMO_MACHINES = [
    ("CNC-01", "CNC Mill", "Hall A", None),
    ("CNC-02", "CNC Mill", "Hall A", ("bearing_failure", 0.9)),
    ("PRESS-01", "Hydraulic Press", "Hall B", None),
    ("PRESS-02", "Hydraulic Press", "Hall B", ("pressure_failure", 0.72)),
    ("COMP-01", "Air Compressor", "Utility Room", ("overheating", 0.95)),
    ("COMP-02", "Air Compressor", "Utility Room", None),
    ("CONV-01", "Conveyor Motor", "Packaging", None),
    ("CONV-02", "Conveyor Motor", "Packaging", ("electrical_failure", 0.72)),
    ("PUMP-01", "Centrifugal Pump", "Cooling Plant", None),
    ("PUMP-02", "Centrifugal Pump", "Cooling Plant", None),
]

# Name prefix and location for each machine type found in the CSV.
TYPE_INFO = {
    "CNC Mill": ("CNC", "Hall A"),
    "Hydraulic Press": ("PRESS", "Hall B"),
    "Air Compressor": ("COMP", "Utility Room"),
    "Conveyor Motor": ("CONV", "Packaging"),
    "Centrifugal Pump": ("PUMP", "Cooling Plant"),
}


def save_machine(db, predictor: Predictor, i: int, name: str, mtype: str, location: str,
                 series: pd.DataFrame) -> None:
    """Insert one machine with its readings, then predictions and alerts if a model is loaded."""
    machine = Machine(name=name, machine_type=mtype, location=location,
                      install_date=date(2019 + i % 5, 1 + i % 12, 1 + i % 28))
    db.add(machine)
    db.flush()

    label_cols = [c for c in ("failure_type", "hours_to_failure") if c in series.columns]
    rows = series[["timestamp", *SENSOR_COLUMNS, *label_cols]].to_dict("records")
    for r in rows:
        r["timestamp"] = pd.Timestamp(r["timestamp"]).to_pydatetime()
        r["machine_id"] = machine.id
        for c in label_cols:  # NaN (empty cell in the CSV) -> NULL
            if pd.isna(r[c]):
                r[c] = None
    db.execute(insert(SensorReading), rows)

    readings = db.scalars(select(SensorReading).where(SensorReading.machine_id == machine.id)
                          .order_by(SensorReading.timestamp)).all()
    print(f"  {name:<9} {mtype:<17} {len(readings)} readings", end="")

    if predictor.is_loaded and readings:
        frame = pd.DataFrame([{**r.values(), "timestamp": r.timestamp, "reading_id": r.id}
                              for r in readings])
        frame["machine_id"] = machine.id
        frame["machine_type"] = mtype
        feats = build_features(frame)
        results = predictor.predict_frame(feats)
        by_reading = {r.id: r for r in readings}
        preds = []
        for reading_id, raw in zip(feats["reading_id"], results):
            res = interpret(raw)
            preds.append(Prediction(
                machine_id=machine.id, reading_id=int(reading_id),
                timestamp=by_reading[int(reading_id)].timestamp,
                failure_probability=res["failure_probability"],
                predicted_failure_type=res["predicted_failure_type"],
                risk_level=res["risk_level"],
                class_probabilities=res["class_probabilities"],
                model_version=res["model_version"],
            ))
        db.add_all(preds)
        db.flush()
        latest = preds[-1]
        machine.status = latest.risk_level
        alert_service.evaluate_prediction(db, machine, latest)
        print(f"  -> {latest.risk_level} ({latest.failure_probability:.0%})", end="")
    print()


def seed_from_csv(db, predictor: Predictor, path: Path, hours: int, keep_timestamps: bool) -> None:
    df = pd.read_csv(path, parse_dates=["timestamp"])
    missing = {"machine_id", "machine_type", "timestamp", *SENSOR_COLUMNS} - set(df.columns)
    if missing:
        raise SystemExit(f"{path} is missing columns: {', '.join(sorted(missing))}")
    df = df.dropna(subset=SENSOR_COLUMNS).sort_values(["machine_id", "timestamp"])

    if not keep_timestamps:
        # Move the whole dataset so its newest reading is the current hour.
        now = pd.Timestamp(utcnow().replace(minute=0, second=0, microsecond=0))
        df["timestamp"] = df["timestamp"] + (now - df["timestamp"].max())

    print(f"Loading {df['machine_id'].nunique()} machines from {path}")
    counters: dict[str, int] = {}
    for i, (csv_id, group) in enumerate(df.groupby("machine_id", sort=True)):
        mtype = str(group["machine_type"].iloc[0])
        prefix, location = TYPE_INFO.get(mtype, (mtype.split()[0].upper(), "Plant"))
        counters[prefix] = counters.get(prefix, 0) + 1
        name = f"{prefix}-{counters[prefix]:02d}"
        if hours > 0:
            group = group[group["timestamp"] > group["timestamp"].max() - pd.Timedelta(hours=hours)]
        save_machine(db, predictor, i, name, mtype, location, group)


def seed_synthetic(db, predictor: Predictor, hours: int, seed: int) -> None:
    rng = np.random.default_rng(seed)
    end = utcnow().replace(minute=0, second=0, microsecond=0)
    start = end - timedelta(hours=hours - 1)
    for i, (name, mtype, location, forced) in enumerate(DEMO_MACHINES):
        series = generate_machine_series(i + 1, mtype, start, hours, rng,
                                         failure_rate=1 / 1500, forced_failure=forced)
        save_machine(db, predictor, i, name, mtype, location, series)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--reset", action="store_true", help="drop all data first")
    parser.add_argument("--hours", type=int, default=168,
                        help="hours of history per machine (0 = everything in the CSV)")
    parser.add_argument("--csv", default=str(RAW_DATA_PATH), help="sensor CSV to load")
    parser.add_argument("--keep-timestamps", action="store_true",
                        help="keep the CSV's original dates instead of ending at the current hour")
    parser.add_argument("--synthetic", action="store_true", help="generate demo data instead of reading the CSV")
    parser.add_argument("--seed", type=int, default=7, help="random seed for --synthetic")
    args = parser.parse_args()

    if args.synthetic and args.hours <= 0:
        parser.error("--synthetic needs --hours > 0")

    if args.reset:
        reset_db()
    else:
        init_db()

    predictor = Predictor(settings.MODEL_PATH)
    if not predictor.load():
        print("WARNING: no trained model found, so only machines and readings will be created. "
              "Run `python -m ml.train` and then `python -m scripts.seed_db --reset`.")

    with SessionLocal() as db:
        if db.scalar(select(func.count(Machine.id))):
            print("Database already has machines. Use --reset to start over.")
            return
        if args.synthetic:
            seed_synthetic(db, predictor, args.hours, args.seed)
        else:
            seed_from_csv(db, predictor, Path(args.csv), args.hours, args.keep_timestamps)
        db.commit()
    print("Seeding complete.")


if __name__ == "__main__":
    main()

"""Run the ML model on sensor readings, store results and raise alerts."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.models import Machine, Prediction, SensorReading
from app.schemas.prediction import PredictionRequest, PredictionResult
from app.services import alert_service, sensor_service
from app.services.machine_service import get_machine
from app.utils.helpers import recommendation, risk_level
from ml.config import NO_FAILURE, ROLLING_WINDOW, SENSOR_COLUMNS
from ml.predictor import Predictor


def interpret(raw: dict) -> dict:
    """Turn raw model output into risk level, displayed failure type and recommendation."""
    risk = risk_level(raw["failure_probability"])
    failure_type = NO_FAILURE if risk == "healthy" else raw["most_likely_failure"]
    return {
        "failure_probability": raw["failure_probability"],
        "predicted_failure_type": failure_type,
        "risk_level": risk,
        "recommendation": recommendation(failure_type, risk),
        "class_probabilities": raw["class_probabilities"],
        "model_version": raw["model_version"],
    }


def store_prediction(db: Session, machine: Machine, reading: SensorReading | None, raw: dict,
                     raise_alert: bool = True) -> Prediction:
    result = interpret(raw)
    prediction = Prediction(
        machine_id=machine.id,
        reading_id=reading.id if reading else None,
        timestamp=reading.timestamp if reading else None,
        failure_probability=result["failure_probability"],
        predicted_failure_type=result["predicted_failure_type"],
        risk_level=result["risk_level"],
        class_probabilities=result["class_probabilities"],
        model_version=result["model_version"],
    )
    db.add(prediction)
    db.flush()
    machine.status = result["risk_level"]
    if raise_alert:
        alert_service.evaluate_prediction(db, machine, prediction)
    return prediction


def predict_for_reading(db: Session, predictor: Predictor, machine: Machine, reading: SensorReading) -> Prediction:
    """Predict using the reading plus the machine's preceding readings, then commit."""
    window = sensor_service.get_window(db, machine.id, ROLLING_WINDOW, up_to=reading)
    raw = predictor.predict_from_history(machine.machine_type, [r.values() for r in window])
    prediction = store_prediction(db, machine, reading, raw)
    db.commit()
    db.refresh(prediction)
    return prediction


def predict_latest(db: Session, predictor: Predictor, machine_id: int) -> Prediction:
    machine = get_machine(db, machine_id)
    window = sensor_service.get_window(db, machine_id, 1)
    if not window:
        raise NotFoundError("Sensor readings for machine", machine_id)
    return predict_for_reading(db, predictor, machine, window[-1])


def predict_adhoc(db: Session, predictor: Predictor, req: PredictionRequest) -> PredictionResult:
    """Predict from submitted values without storing anything."""
    current = {c: getattr(req, c) for c in SENSOR_COLUMNS}
    if req.machine_id is not None:
        machine = get_machine(db, req.machine_id)
        machine_type = machine.machine_type
        history = sensor_service.get_window(db, machine.id, ROLLING_WINDOW - 1)
        readings = [r.values() for r in history] + [current]
    else:
        machine_type = req.machine_type
        readings = [current]
    return PredictionResult(**interpret(predictor.predict_from_history(machine_type, readings)))


def get_history(db: Session, machine_id: int, limit: int = 200) -> list[Prediction]:
    get_machine(db, machine_id)
    stmt = (select(Prediction).where(Prediction.machine_id == machine_id)
            .order_by(Prediction.timestamp.desc(), Prediction.id.desc()).limit(limit))
    return list(reversed(db.scalars(stmt).all()))

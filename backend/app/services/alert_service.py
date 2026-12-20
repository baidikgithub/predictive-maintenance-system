"""Create and manage alerts raised from predictions."""
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.core.exceptions import NotFoundError
from app.models import Alert, Machine, Prediction
from app.utils.helpers import FAILURE_LABELS, recommendation, utcnow

ACTIVE_STATUSES = ("open", "acknowledged")


def evaluate_prediction(db: Session, machine: Machine, prediction: Prediction) -> Alert | None:
    """Open (or escalate) an alert if the prediction is warning/critical.

    Only one active alert is kept per machine, so a stream of high-risk readings
    doesn't flood the alert list.
    """
    severity = prediction.risk_level
    if severity not in ("warning", "critical"):
        return None

    label = FAILURE_LABELS.get(prediction.predicted_failure_type, prediction.predicted_failure_type)
    message = (f"{machine.name}: {prediction.failure_probability:.0%} probability of {label.lower()} "
               f"within 24h. {recommendation(prediction.predicted_failure_type, severity)}")

    existing = db.scalar(
        select(Alert)
        .where(Alert.machine_id == machine.id, Alert.status.in_(ACTIVE_STATUSES))
        .order_by(Alert.created_at.desc())
    )
    if existing is not None:
        if severity == "critical" and existing.severity == "warning":
            existing.severity = "critical"
            existing.status = "open"
            existing.message = message
            existing.failure_type = prediction.predicted_failure_type
            existing.failure_probability = prediction.failure_probability
            existing.prediction_id = prediction.id
        return existing

    alert = Alert(
        machine_id=machine.id,
        prediction_id=prediction.id,
        severity=severity,
        failure_type=prediction.predicted_failure_type,
        failure_probability=prediction.failure_probability,
        message=message,
        created_at=prediction.timestamp,
        updated_at=prediction.timestamp,
    )
    db.add(alert)
    return alert


def list_alerts(db: Session, status: str | None = None, machine_id: int | None = None,
                limit: int = 100) -> list[Alert]:
    stmt = select(Alert).options(selectinload(Alert.machine))
    if status:
        stmt = stmt.where(Alert.status == status)
    if machine_id is not None:
        stmt = stmt.where(Alert.machine_id == machine_id)
    stmt = stmt.order_by(Alert.created_at.desc(), Alert.id.desc()).limit(limit)
    return list(db.scalars(stmt).all())


def count_alerts(db: Session, status: str, severity: str | None = None) -> int:
    stmt = select(func.count(Alert.id)).where(Alert.status == status)
    if severity:
        stmt = stmt.where(Alert.severity == severity)
    return db.scalar(stmt) or 0


def update_status(db: Session, alert_id: int, status: str) -> Alert:
    alert = db.get(Alert, alert_id)
    if alert is None:
        raise NotFoundError("Alert", alert_id)
    alert.status = status
    alert.resolved_at = utcnow() if status == "resolved" else None
    db.commit()
    db.refresh(alert)
    return alert

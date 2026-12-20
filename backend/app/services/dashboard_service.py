"""Aggregate fleet-wide figures for the dashboard."""
from collections import Counter, defaultdict
from datetime import timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Prediction
from app.schemas.alert import AlertOut
from app.schemas.dashboard import DashboardSummary, RiskTrendPoint
from app.services import alert_service, machine_service, sensor_service

STATUSES = ("healthy", "warning", "critical", "unknown")


def risk_trend(db: Session, hours: int = 48) -> list[RiskTrendPoint]:
    """Hourly average and maximum failure probability across the fleet."""
    latest = db.scalar(select(func.max(Prediction.timestamp)))
    if latest is None:
        return []
    since = latest - timedelta(hours=hours)
    rows = db.execute(
        select(Prediction.timestamp, Prediction.failure_probability).where(Prediction.timestamp >= since)
    ).all()
    buckets: dict = defaultdict(list)
    for ts, prob in rows:
        buckets[ts.replace(minute=0, second=0, microsecond=0)].append(prob)
    return [
        RiskTrendPoint(timestamp=ts, avg_probability=round(sum(p) / len(p), 4), max_probability=round(max(p), 4))
        for ts, p in sorted(buckets.items())
    ]


def get_summary(db: Session) -> DashboardSummary:
    machines = machine_service.list_machines(db)
    counts = Counter(m.status for m in machines)
    probs = [m.latest_failure_probability for m in machines if m.latest_failure_probability is not None]
    at_risk = sorted(
        (m for m in machines if m.status in ("warning", "critical")),
        key=lambda m: m.latest_failure_probability or 0,
        reverse=True,
    )
    failure_counts = Counter(m.latest_failure_type for m in at_risk if m.latest_failure_type)

    return DashboardSummary(
        total_machines=len(machines),
        status_counts={s: counts.get(s, 0) for s in STATUSES},
        open_alerts=alert_service.count_alerts(db, "open"),
        critical_alerts=alert_service.count_alerts(db, "open", "critical"),
        avg_failure_probability=round(sum(probs) / len(probs), 4) if probs else None,
        readings_last_24h=sensor_service.count_since(db, 24),
        at_risk_machines=at_risk[:6],
        recent_alerts=[AlertOut.model_validate(a) for a in alert_service.list_alerts(db, limit=6)],
        failure_type_counts=dict(failure_counts),
        risk_trend=risk_trend(db),
    )

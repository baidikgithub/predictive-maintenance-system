"""Shared helpers: time, risk levels and maintenance recommendations."""
from datetime import datetime, timezone

from app.core.config import settings

FAILURE_LABELS = {
    "none": "No failure",
    "overheating": "Overheating",
    "bearing_failure": "Bearing failure",
    "pressure_failure": "Pressure failure",
    "electrical_failure": "Electrical failure",
}

_ACTIONS = {
    "overheating": "Check the cooling system, coolant level, fans and filters, and reduce load until temperature normalises.",
    "bearing_failure": "Inspect bearings and lubrication, check shaft alignment and balance, and plan bearing replacement.",
    "pressure_failure": "Inspect seals, hoses and valves for leaks, and check the pump and pressure regulator.",
    "electrical_failure": "Inspect the power supply, wiring, connectors and motor windings for voltage drops or faults.",
}


def utcnow() -> datetime:
    """Current UTC time as a naive datetime (how timestamps are stored)."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


def to_naive_utc(dt: datetime) -> datetime:
    if dt.tzinfo is not None:
        dt = dt.astimezone(timezone.utc).replace(tzinfo=None)
    return dt


def risk_level(probability: float) -> str:
    if probability >= settings.CRITICAL_THRESHOLD:
        return "critical"
    if probability >= settings.WARNING_THRESHOLD:
        return "warning"
    return "healthy"


def recommendation(failure_type: str, risk: str) -> str:
    if risk == "healthy" or failure_type == "none":
        return "Operating normally. Continue routine monitoring."
    action = _ACTIONS.get(failure_type, "Inspect the machine.")
    if risk == "critical":
        return f"Immediate action: stop or derate the machine. {action}"
    return f"Schedule maintenance within 48 hours. {action}"

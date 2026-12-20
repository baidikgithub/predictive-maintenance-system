"""Pydantic schemas for the dashboard summary."""
from pydantic import BaseModel

from app.schemas.alert import AlertOut
from app.schemas.common import UTCDatetime
from app.schemas.machine import MachineOut


class RiskTrendPoint(BaseModel):
    timestamp: UTCDatetime
    avg_probability: float
    max_probability: float


class DashboardSummary(BaseModel):
    total_machines: int
    status_counts: dict[str, int]
    open_alerts: int
    critical_alerts: int
    avg_failure_probability: float | None
    readings_last_24h: int
    at_risk_machines: list[MachineOut]
    recent_alerts: list[AlertOut]
    failure_type_counts: dict[str, int]
    risk_trend: list[RiskTrendPoint]

"""Pydantic schemas for alerts."""
from typing import Literal

from pydantic import BaseModel

from app.schemas.common import ORMModel, UTCDatetime

AlertStatus = Literal["open", "acknowledged", "resolved"]


class AlertOut(ORMModel):
    id: int
    machine_id: int
    machine_name: str | None = None
    prediction_id: int | None = None
    severity: str
    failure_type: str
    failure_probability: float
    message: str
    status: str
    created_at: UTCDatetime
    updated_at: UTCDatetime
    resolved_at: UTCDatetime | None = None


class AlertUpdate(BaseModel):
    status: AlertStatus

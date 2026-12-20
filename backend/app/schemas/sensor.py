"""Pydantic schemas for sensor readings."""
from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.common import ORMModel, UTCDatetime
from ml.config import SENSOR_LIMITS

_T, _V, _P, _U, _R = (SENSOR_LIMITS[k] for k in
                      ("temperature", "vibration", "pressure", "voltage", "rotational_speed"))


class SensorValues(BaseModel):
    temperature: float = Field(ge=_T[0], le=_T[1], description="°C")
    vibration: float = Field(ge=_V[0], le=_V[1], description="mm/s RMS")
    pressure: float = Field(ge=_P[0], le=_P[1], description="bar")
    voltage: float = Field(ge=_U[0], le=_U[1], description="V")
    rotational_speed: float = Field(ge=_R[0], le=_R[1], description="rpm")


class SensorReadingIn(SensorValues):
    machine_id: int
    timestamp: datetime | None = None  # defaults to now


class SensorReadingOut(ORMModel):
    id: int
    machine_id: int
    timestamp: UTCDatetime
    temperature: float
    vibration: float
    pressure: float
    voltage: float
    rotational_speed: float
    failure_type: str | None = None  # recorded label from the source CSV, if any
    hours_to_failure: float | None = None

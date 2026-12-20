"""Pydantic schemas for machines."""
from datetime import date

from pydantic import BaseModel, Field, field_validator

from app.schemas.common import ORMModel, UTCDatetime
from ml.synthetic import MACHINE_TYPES


def _check_type(value: str | None) -> str | None:
    if value is not None and value not in MACHINE_TYPES:
        raise ValueError(f"machine_type must be one of: {', '.join(MACHINE_TYPES)}")
    return value


class MachineBase(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    machine_type: str
    location: str | None = Field(default=None, max_length=100)
    install_date: date | None = None

    _validate_type = field_validator("machine_type")(_check_type)


class MachineCreate(MachineBase):
    pass


class MachineUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    machine_type: str | None = None
    location: str | None = Field(default=None, max_length=100)
    install_date: date | None = None

    _validate_type = field_validator("machine_type")(_check_type)


class MachineOut(ORMModel):
    id: int
    name: str
    machine_type: str
    location: str | None = None
    install_date: date | None = None
    status: str
    created_at: UTCDatetime
    latest_failure_probability: float | None = None
    latest_failure_type: str | None = None
    last_reading_at: UTCDatetime | None = None

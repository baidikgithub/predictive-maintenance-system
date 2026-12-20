"""Pydantic schemas for predictions."""
from pydantic import BaseModel, computed_field, model_validator

from app.schemas.common import ORMModel, UTCDatetime
from app.schemas.machine import _check_type
from app.schemas.sensor import SensorReadingOut, SensorValues
from app.utils.helpers import recommendation


class PredictionRequest(SensorValues):
    """Ad-hoc prediction. Give machine_id to use that machine's recent history,
    or machine_type to predict from these values alone."""
    machine_id: int | None = None
    machine_type: str | None = None

    @model_validator(mode="after")
    def _need_context(self):
        if self.machine_id is None and self.machine_type is None:
            raise ValueError("Provide machine_id or machine_type")
        _check_type(self.machine_type)
        return self


class PredictionResult(BaseModel):
    failure_probability: float
    predicted_failure_type: str
    risk_level: str
    recommendation: str
    class_probabilities: dict[str, float]
    model_version: str


class PredictionOut(ORMModel):
    id: int
    machine_id: int
    reading_id: int | None
    timestamp: UTCDatetime
    failure_probability: float
    predicted_failure_type: str
    risk_level: str
    class_probabilities: dict[str, float]
    model_version: str

    @computed_field
    @property
    def recommendation(self) -> str:
        return recommendation(self.predicted_failure_type, self.risk_level)


class ReadingIngestResponse(BaseModel):
    reading: SensorReadingOut
    prediction: PredictionOut | None = None
    detail: str | None = None


class ModelInfo(BaseModel):
    loaded: bool
    path: str
    model_name: str | None = None
    version: str | None = None
    trained_at: str | None = None
    classes: list[str] | None = None
    feature_columns: list[str] | None = None
    metrics: dict | None = None

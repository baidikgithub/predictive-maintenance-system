"""Ingest sensor readings and query history."""
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_predictor
from app.core.security import require_api_key
from app.schemas.prediction import PredictionOut, ReadingIngestResponse
from app.schemas.sensor import SensorReadingIn, SensorReadingOut
from app.services import machine_service, prediction_service, sensor_service
from ml.predictor import Predictor

router = APIRouter()


@router.post("/readings", response_model=ReadingIngestResponse, status_code=status.HTTP_201_CREATED,
             dependencies=[Depends(require_api_key)])
def ingest_reading(data: SensorReadingIn, db: Session = Depends(get_db),
                   predictor: Predictor = Depends(get_predictor)):
    """Store a reading and, if a model is loaded, predict failure risk for it."""
    machine = machine_service.get_machine(db, data.machine_id)
    reading = sensor_service.add_reading(db, data)
    if not predictor.is_loaded:
        db.commit()
        return ReadingIngestResponse(reading=SensorReadingOut.model_validate(reading),
                                     detail="Reading stored; no model loaded so no prediction was made.")
    prediction = prediction_service.predict_for_reading(db, predictor, machine, reading)
    return ReadingIngestResponse(reading=SensorReadingOut.model_validate(reading),
                                 prediction=PredictionOut.model_validate(prediction))


@router.get("/readings/{machine_id}", response_model=list[SensorReadingOut])
def get_readings(machine_id: int, limit: int = Query(100, ge=1, le=5000),
                 hours: int | None = Query(None, ge=1, le=24 * 365), db: Session = Depends(get_db)):
    machine_service.get_machine(db, machine_id)
    return sensor_service.get_readings(db, machine_id, limit=limit, hours=hours)

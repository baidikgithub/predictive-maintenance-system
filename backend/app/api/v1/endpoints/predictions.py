"""Failure predictions."""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_predictor
from app.core.security import require_api_key
from app.schemas.prediction import ModelInfo, PredictionOut, PredictionRequest, PredictionResult
from app.services import prediction_service
from ml.predictor import Predictor

router = APIRouter()


@router.post("/predict", response_model=PredictionResult)
def predict(req: PredictionRequest, db: Session = Depends(get_db), predictor: Predictor = Depends(get_predictor)):
    """Predict failure risk for submitted sensor values (nothing is stored)."""
    return prediction_service.predict_adhoc(db, predictor, req)


@router.post("/machines/{machine_id}/run", response_model=PredictionOut)
def run_for_machine(machine_id: int, db: Session = Depends(get_db),
                    predictor: Predictor = Depends(get_predictor)):
    """Re-run the model on a machine's latest reading and store the result."""
    return prediction_service.predict_latest(db, predictor, machine_id)


@router.get("/machines/{machine_id}", response_model=list[PredictionOut])
def prediction_history(machine_id: int, limit: int = Query(200, ge=1, le=5000), db: Session = Depends(get_db)):
    return prediction_service.get_history(db, machine_id, limit)


@router.get("/model", response_model=ModelInfo)
def model_info(predictor: Predictor = Depends(get_predictor)):
    return predictor.info()


@router.post("/model/reload", response_model=ModelInfo, dependencies=[Depends(require_api_key)])
def reload_model(predictor: Predictor = Depends(get_predictor)):
    """Load the model file again, e.g. after retraining."""
    predictor.load()
    return predictor.info()

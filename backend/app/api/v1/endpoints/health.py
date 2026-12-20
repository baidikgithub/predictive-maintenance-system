"""Service and model status check."""
from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_predictor
from ml.predictor import Predictor

router = APIRouter()


@router.get("/health")
def health(db: Session = Depends(get_db), predictor: Predictor = Depends(get_predictor)):
    try:
        db.execute(text("SELECT 1"))
        database = "ok"
    except Exception:  # pragma: no cover
        database = "error"
    return {
        "status": "ok" if database == "ok" else "degraded",
        "database": database,
        "model_loaded": predictor.is_loaded,
        "model_version": predictor.version,
    }

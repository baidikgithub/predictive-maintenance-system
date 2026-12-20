"""Alerts raised when failure probability crosses a threshold."""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.alert import AlertOut, AlertStatus, AlertUpdate
from app.services import alert_service

router = APIRouter()


@router.get("", response_model=list[AlertOut])
def list_alerts(status: AlertStatus | None = None, machine_id: int | None = None,
                limit: int = Query(100, ge=1, le=1000), db: Session = Depends(get_db)):
    return alert_service.list_alerts(db, status=status, machine_id=machine_id, limit=limit)


@router.patch("/{alert_id}", response_model=AlertOut)
def update_alert(alert_id: int, data: AlertUpdate, db: Session = Depends(get_db)):
    return alert_service.update_status(db, alert_id, data.status)

"""Aggregates all v1 endpoint routers."""
from fastapi import APIRouter

from app.api.v1.endpoints import alerts, dashboard, health, machines, predictions, sensors

api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])
api_router.include_router(machines.router, prefix="/machines", tags=["machines"])
api_router.include_router(sensors.router, prefix="/sensors", tags=["sensors"])
api_router.include_router(predictions.router, prefix="/predictions", tags=["predictions"])
api_router.include_router(alerts.router, prefix="/alerts", tags=["alerts"])
api_router.include_router(dashboard.router, prefix="/dashboard", tags=["dashboard"])

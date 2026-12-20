"""CRUD endpoints for machines."""
from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.machine import MachineCreate, MachineOut, MachineUpdate
from app.services import machine_service
from ml.synthetic import MACHINE_TYPES

router = APIRouter()


@router.get("", response_model=list[MachineOut])
def list_machines(db: Session = Depends(get_db)):
    return machine_service.list_machines(db)


@router.get("/types")
def machine_types():
    """Supported machine types with their nominal (healthy) sensor values."""
    return [{"name": name, "nominal": nominal} for name, nominal in MACHINE_TYPES.items()]


@router.post("", response_model=MachineOut, status_code=status.HTTP_201_CREATED)
def create_machine(data: MachineCreate, db: Session = Depends(get_db)):
    return machine_service.create_machine(db, data)


@router.get("/{machine_id}", response_model=MachineOut)
def get_machine(machine_id: int, db: Session = Depends(get_db)):
    return machine_service.get_machine_out(db, machine_id)


@router.patch("/{machine_id}", response_model=MachineOut)
def update_machine(machine_id: int, data: MachineUpdate, db: Session = Depends(get_db)):
    return machine_service.update_machine(db, machine_id, data)


@router.delete("/{machine_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_machine(machine_id: int, db: Session = Depends(get_db)):
    machine_service.delete_machine(db, machine_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)

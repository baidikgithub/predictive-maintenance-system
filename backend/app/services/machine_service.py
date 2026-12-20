"""Business logic for machines."""
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.models import Machine, Prediction, SensorReading
from app.schemas.machine import MachineCreate, MachineOut, MachineUpdate


def get_machine(db: Session, machine_id: int) -> Machine:
    machine = db.get(Machine, machine_id)
    if machine is None:
        raise NotFoundError("Machine", machine_id)
    return machine


def latest_predictions(db: Session, machine_ids: list[int] | None = None) -> dict[int, Prediction]:
    latest_ids = select(func.max(Prediction.id)).group_by(Prediction.machine_id)
    if machine_ids is not None:
        latest_ids = latest_ids.where(Prediction.machine_id.in_(machine_ids))
    preds = db.scalars(select(Prediction).where(Prediction.id.in_(latest_ids))).all()
    return {p.machine_id: p for p in preds}


def last_reading_times(db: Session, machine_ids: list[int] | None = None) -> dict:
    stmt = select(SensorReading.machine_id, func.max(SensorReading.timestamp)).group_by(SensorReading.machine_id)
    if machine_ids is not None:
        stmt = stmt.where(SensorReading.machine_id.in_(machine_ids))
    return dict(db.execute(stmt).all())


def to_out(machine: Machine, prediction: Prediction | None, last_reading_at=None) -> MachineOut:
    out = MachineOut.model_validate(machine)
    if prediction is not None:
        out.latest_failure_probability = prediction.failure_probability
        out.latest_failure_type = prediction.predicted_failure_type
    out.last_reading_at = last_reading_at
    return out


def list_machines(db: Session) -> list[MachineOut]:
    machines = db.scalars(select(Machine).order_by(Machine.name)).all()
    preds = latest_predictions(db)
    times = last_reading_times(db)
    return [to_out(m, preds.get(m.id), times.get(m.id)) for m in machines]


def get_machine_out(db: Session, machine_id: int) -> MachineOut:
    machine = get_machine(db, machine_id)
    preds = latest_predictions(db, [machine_id])
    times = last_reading_times(db, [machine_id])
    return to_out(machine, preds.get(machine_id), times.get(machine_id))


def create_machine(db: Session, data: MachineCreate) -> MachineOut:
    machine = Machine(**data.model_dump())
    db.add(machine)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise ConflictError(f"A machine named '{data.name}' already exists")
    db.refresh(machine)
    return to_out(machine, None)


def update_machine(db: Session, machine_id: int, data: MachineUpdate) -> MachineOut:
    machine = get_machine(db, machine_id)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(machine, field, value)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise ConflictError(f"A machine named '{data.name}' already exists")
    return get_machine_out(db, machine_id)


def delete_machine(db: Session, machine_id: int) -> None:
    db.delete(get_machine(db, machine_id))
    db.commit()

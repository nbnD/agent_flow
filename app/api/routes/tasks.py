from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from uuid import UUID
from app.core.db import get_db
from app.models.task import Task
from app.schemas.task import TaskCreate, TaskOut, TaskUpdate
from app.schemas.outcome import TaskOutcomeIn, TaskOutcomeOut

from datetime import datetime, timezone
from app.services.task_service import compute_priority, sort_tasks_by_priority
from app.models.lead import Lead
from app.services.task_scripts import script_for_task
from app.models.lead import Lead


STAGE_ORDER = {
    "new": 0,
    "contacted": 1,
    "booked": 2,
    "attended": 3,
    "offer": 4,
    "won": 5,
    "lost": 5,
}

TASK_TO_STAGE = {
    "call": "contacted",
    "send_matches": "contacted",
    "inspection": "attended",
    "follow_up": "contacted",
}

def _advance_stage_if_needed(current: str | None, target: str) -> str:
    cur = current or "new"
    if cur not in STAGE_ORDER:
        return target  # if unknown, just set target
    if target not in STAGE_ORDER:
        return cur
    return target if STAGE_ORDER[target] > STAGE_ORDER[cur] else cur

router = APIRouter(prefix="/tasks", tags=["tasks"])

@router.post("", response_model=TaskOut)
def create_task(payload: TaskCreate, db: Session = Depends(get_db)):
    t = Task(**payload.model_dump(), status="open")
    db.add(t)
    db.commit()
    db.refresh(t)
    return t

@router.get("", response_model=list[TaskOut])
def list_tasks(
    db: Session = Depends(get_db),
    lead_id: UUID | None = None,
    status: str | None = None,
):
    q = db.query(Task)
    if lead_id:
        q = q.filter(Task.lead_id == lead_id)
    if status:
        q = q.filter(Task.status == status)
    return q.order_by(Task.due_at.is_(None), Task.due_at.asc(), Task.created_at.desc()).limit(500).all()


# @router.patch("/{task_id}", response_model=TaskOut)
# def update_task(task_id: UUID, payload: TaskUpdate, db: Session = Depends(get_db)):
#     t = db.query(Task).filter(Task.id == task_id).first()
#     if not t:
#         raise HTTPException(404, "Task not found")
#     for k, v in payload.model_dump(exclude_none=True).items():
#         setattr(t, k, v)
#     db.commit()
#     db.refresh(t)
#     return t


@router.patch("/{task_id}", response_model=TaskOut)
def update_task(task_id: UUID, payload: TaskUpdate, db: Session = Depends(get_db)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    data = payload.model_dump(exclude_none=True)

    for key, value in data.items():
        setattr(task, key, value)

    # if task marked done, set completed_at
    if payload.status == "done" and task.completed_at is None:
        from datetime import datetime, timezone
        task.completed_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(task)
    return task


@router.get("/priority")
def list_tasks_by_priority(
    db: Session = Depends(get_db),
    status: str = "open",
):
    tasks = (
        db.query(Task)
        .filter(Task.status == status)
        .all()
    )

    sorted_tasks = sort_tasks_by_priority(tasks)

    return [
        {
            "id": str(t.id),
            "lead_id": str(t.lead_id),
            "task_type": t.task_type,
            "priority": compute_priority(t.task_type),
            "due_at": t.due_at,
            "note": t.note,
            "status": t.status,
        }
        for t in sorted_tasks
    ]


@router.get("/today")
def list_tasks_today(
    db: Session = Depends(get_db),
    status: str = "open",
):
    now = datetime.now(timezone.utc)
    start_of_day = now.replace(hour=0, minute=0, second=0, microsecond=0)
    end_of_day = start_of_day.replace(hour=23, minute=59, second=59, microsecond=999999)

    tasks = (
        db.query(Task)
        .filter(Task.status == status)
        .all()
    )

    # overdue OR due today
    todays = [
        t for t in tasks
        if (
            t.due_at is not None
            and (t.due_at < now or (start_of_day <= t.due_at <= end_of_day))
        )
    ]

    sorted_tasks = sort_tasks_by_priority(todays)

    return [
        {
            "id": str(t.id),
            "lead_id": str(t.lead_id),
            "task_type": t.task_type,
            "priority": compute_priority(t.task_type),
            "due_at": t.due_at,
            "note": t.note,
            "status": t.status,
        }
        for t in sorted_tasks
    ]

@router.get("/today/scripts")
def today_tasks_with_scripts(db: Session = Depends(get_db), status: str = "open"):
    # reuse the same selection logic as /tasks/today by calling it directly would be messy
    # so we replicate the filter safely in Sydney time
    from datetime import datetime, time
    from zoneinfo import ZoneInfo
    from app.services.task_service import sort_tasks_by_priority, compute_priority

    tz = ZoneInfo("Australia/Sydney")
    now = datetime.now(tz)
    start_of_day = datetime.combine(now.date(), time.min, tzinfo=tz)
    end_of_day = datetime.combine(now.date(), time.max, tzinfo=tz)

    tasks = db.query(Task).filter(Task.status == status).all()

    todays = [
        t for t in tasks
        if (
            t.due_at is not None
            and (t.due_at.astimezone(tz) < now or (start_of_day <= t.due_at.astimezone(tz) <= end_of_day))
        )
    ]

    sorted_tasks = sort_tasks_by_priority(todays)

    output = []
    for t in sorted_tasks:
        lead = db.query(Lead).filter(Lead.id == t.lead_id).first()
        lead_snapshot = {
            "full_name": lead.full_name if lead else "",
            "score": lead.score if lead else None,
            "budget_min": lead.budget_min if lead else None,
            "budget_max": lead.budget_max if lead else None,
            "suburbs": lead.suburbs if lead else None,
        }

        scripts = script_for_task(t.task_type, lead_snapshot)

        output.append({
            "task": {
                "id": str(t.id),
                "lead_id": str(t.lead_id),
                "task_type": t.task_type,
                "priority": compute_priority(t.task_type),
                "due_at": t.due_at,
                "due_at_sydney": t.due_at.astimezone(tz).isoformat() if t.due_at else None,
                "note": t.note,
                "status": t.status,
            },
            "scripts": scripts,
        })

    return output

@router.post("/{task_id}/outcome", response_model=TaskOutcomeOut)
def set_task_outcome(task_id: UUID, payload: TaskOutcomeIn, db: Session = Depends(get_db)):
    t = db.query(Task).filter(Task.id == task_id).first()
    if not t:
        raise HTTPException(404, "Task not found")

    # save outcome fields (only if provided)
    if payload.replied is not None:
        t.replied = payload.replied
    if payload.inspection_booked is not None:
        t.inspection_booked = payload.inspection_booked
    if payload.offer_made is not None:
        t.offer_made = payload.offer_made
    if payload.won is not None:
        t.won = payload.won
    if payload.outcome_note is not None:
        t.outcome_note = payload.outcome_note

    # optionally mark done + set completed_at
    if payload.mark_done and t.status != "done":
        t.status = "done"
        t.completed_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(t)

    return {
        "saved": True,
        "task_id": str(t.id),
        "status": t.status,
        "completed_at": t.completed_at,
        "replied": t.replied,
        "inspection_booked": t.inspection_booked,
        "offer_made": t.offer_made,
        "won": t.won,
        "outcome_note": t.outcome_note,
    }

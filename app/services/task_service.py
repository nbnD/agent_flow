from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session
from uuid import UUID
from app.models.task import Task


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)

def create_task_if_missing(
    db: Session,
    lead_id: UUID,
    task_type: str,
    due_at: datetime | None,
    note: str | None,
) -> Task:
    # idempotency: do not duplicate open task of same type for same lead
    existing = (
        db.query(Task)
        .filter(Task.lead_id == lead_id, Task.task_type == task_type, Task.status == "open")
        .first()
    )
    if existing:
        return existing

    t = Task(lead_id=lead_id, task_type=task_type, due_at=due_at, note=note, status="open")
    db.add(t)
    db.commit()
    db.refresh(t)
    return t

def auto_tasks_for_buyer_score(db: Session, lead_id: UUID, score: str) -> list[Task]:
    now = _utcnow()
    created: list[Task] = []

    if score == "hot":
        created.append(
            create_task_if_missing(
                db,
                lead_id,
                "call",
                now + timedelta(hours=2),
                "Call lead within 2 hours and offer 2 inspection times.",
            )
        )
        created.append(
            create_task_if_missing(
                db,
                lead_id,
                "send_matches",
                now + timedelta(hours=6),
                "Send 2–3 matching listings + confirm must-haves.",
            )
        )
        created.append(
            create_task_if_missing(
                db,
                lead_id,
                "follow_up",
                now + timedelta(days=1),
                "Follow up next day if no response.",
            )
        )

    elif score == "warm":
        created.append(
            create_task_if_missing(
                db,
                lead_id,
                "send_matches",
                now + timedelta(days=1),
                "Send shortlist + ask preferred inspection day/time.",
            )
        )
        created.append(
            create_task_if_missing(
                db,
                lead_id,
                "follow_up",
                now + timedelta(days=1),
                "Follow up tomorrow (warm lead).",
            )
        )

    else:  # cold
        created.append(
            create_task_if_missing(
                db,
                lead_id,
                "follow_up",
                now + timedelta(days=4),
                "Nurture follow-up in 3–5 days with helpful options.",
            )
        )

    return created


PRIORITY_MAP = {
    "call": "P0",
    "inspection": "P0",
    "send_matches": "P1",
    "follow_up": "P2",
}

PRIORITY_ORDER = {"P0": 0, "P1": 1, "P2": 2}


def compute_priority(task_type: str) -> str:
    return PRIORITY_MAP.get(task_type, "P2")


def sort_tasks_by_priority(tasks: list):
    now = datetime.now(timezone.utc)

    def sort_key(t):
        overdue = t.due_at is not None and t.due_at < now
        priority = PRIORITY_ORDER[compute_priority(t.task_type)]
        due_time = t.due_at or datetime.max.replace(tzinfo=timezone.utc)
        return (
            not overdue,   # overdue first
            priority,      # P0 → P1 → P2
            due_time,      # earliest first
        )

    return sorted(tasks, key=sort_key)
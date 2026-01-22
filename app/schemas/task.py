from pydantic import BaseModel
from uuid import UUID
from datetime import datetime
from typing import Literal

TaskType = Literal["call", "follow_up", "inspection", "send_matches"]
TaskStatus = Literal["open", "done", "cancelled"]

class TaskCreate(BaseModel):
    lead_id: UUID
    task_type: TaskType
    due_at: datetime | None = None
    note: str | None = None

class TaskOut(BaseModel):
    id: UUID
    lead_id: UUID
    task_type: TaskType
    status: TaskStatus
    due_at: datetime | None
    note: str | None

    # ✅ add these:
    replied: bool | None = None
    inspection_booked: bool | None = None
    offer_made: bool | None = None
    won: bool | None = None
    completed_at: datetime | None = None
    outcome_note: str | None = None

    class Config:
        from_attributes = True

class TaskUpdate(BaseModel):
    status: TaskStatus | None = None
    due_at: datetime | None = None
    note: str | None = None

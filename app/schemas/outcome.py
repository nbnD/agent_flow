from pydantic import BaseModel
from datetime import datetime

class TaskOutcomeIn(BaseModel):
    replied: bool | None = None
    inspection_booked: bool | None = None
    offer_made: bool | None = None
    won: bool | None = None
    outcome_note: str | None = None

    # optional behavior switches
    mark_done: bool = True

class TaskOutcomeOut(BaseModel):
    saved: bool
    task_id: str
    status: str
    completed_at: datetime | None
    replied: bool | None
    inspection_booked: bool | None
    offer_made: bool | None
    won: bool | None
    outcome_note: str | None

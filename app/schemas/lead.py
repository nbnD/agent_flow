from pydantic import BaseModel, EmailStr
from typing import Literal

class LeadCreate(BaseModel):
    lead_type: Literal["buyer", "seller"]
    full_name: str
    phone: str | None = None
    email: EmailStr | None = None
    notes: str | None = None

class LeadUpdate(BaseModel):
    stage: str | None = None
    notes: str | None = None

from pydantic import BaseModel, EmailStr
from typing import Literal
from uuid import UUID

class LeadOut(BaseModel):
    id: UUID
    lead_type: str
    full_name: str
    phone: str | None
    email: str | None
    stage: str
    score: str | None
    timeline: str | None
    finance_status: str | None
    budget_min: int | None
    budget_max: int | None
    suburbs: list[str] | None
    summary: str | None
    next_action: str | None

    class Config:
        from_attributes = True


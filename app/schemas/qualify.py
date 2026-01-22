from pydantic import BaseModel

class BuyerQualifyIn(BaseModel):
    timeline: str | None = None            # "0-3 months", "3-6 months", etc.
    finance_status: str | None = None      # "pre-approved", "in progress", "no"
    budget_min: int | None = None
    budget_max: int | None = None
    suburbs: list[str] | None = None
    must_haves: list[str] | None = None

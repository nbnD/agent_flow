from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.db import get_db
from app.models.lead import Lead
from app.schemas.qualify import BuyerQualifyIn
from app.services.qualification_service import qualify_buyer
from uuid import UUID
from app.services.task_service import auto_tasks_for_buyer_score

router = APIRouter(prefix="/qualify", tags=["qualify"])

@router.post("/buyer/{lead_id}")
def qualify_buyer_endpoint(lead_id: UUID, payload: BuyerQualifyIn, db: Session = Depends(get_db)):
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(404, "Lead not found")
    if lead.lead_type != "buyer":
        raise HTTPException(400, "This endpoint is for buyer leads only")

    result = qualify_buyer(lead.full_name, payload.model_dump())

    lead.score = result["score"]
    lead.timeline = result["timeline"]
    lead.finance_status = result["finance_status"]
    lead.budget_min = result["budget_min"]
    lead.budget_max = result["budget_max"]
    lead.suburbs = result["suburbs"]
    lead.summary = result["summary"]
    lead.next_action = result["next_action"]
    db.commit()
    tasks = auto_tasks_for_buyer_score(db, lead.id, lead.score)

    return {
    "saved": True,
    "score": result["score"],
    "next_action": result["next_action"],
    "follow_up_sms": result["follow_up_sms"],
    "follow_up_email": result["follow_up_email"],
    "tasks_created": [
        {"id": str(t.id), "task_type": t.task_type, "due_at": t.due_at, "note": t.note, "status": t.status}
        for t in tasks
    ],
}


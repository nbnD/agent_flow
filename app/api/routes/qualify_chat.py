from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.models.lead import Lead
from app.services.buyer_questions import BUYER_QUESTIONS
from app.services.qualification_service import qualify_buyer
from app.services.task_service import auto_tasks_for_buyer_score

router = APIRouter(prefix="/qualify/buyer", tags=["qualify-chat"])


@router.get("/{lead_id}/next")
def next_question(lead_id: UUID, db: Session = Depends(get_db)):
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(404, "Lead not found")
    if lead.lead_type != "buyer":
        raise HTTPException(400, "This endpoint is for buyer leads only")

    answers = lead.buyer_answers or {}

    for idx, q in enumerate(BUYER_QUESTIONS, start=1):
        if q["key"] not in answers:
            return {
                "done": False,
                "step": idx,
                "total": len(BUYER_QUESTIONS),
                "key": q["key"],
                "question": q["question"],
                "answered_keys": list(answers.keys()),
            }

    return {"done": True, "message": "All questions answered. Call POST /qualify/buyer/{lead_id}/finalize."}


@router.post("/{lead_id}/answer")
def save_answer(lead_id: UUID, payload: dict, db: Session = Depends(get_db)):
    """
    payload example:
    { "key": "suburbs", "value": "Parramatta, Wentworth Point" }
    """
    key = payload.get("key")
    value = payload.get("value")

    if not key:
        raise HTTPException(400, "Missing 'key' in request body")

    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(404, "Lead not found")
    if lead.lead_type != "buyer":
        raise HTTPException(400, "This endpoint is for buyer leads only")

    answers = lead.buyer_answers or {}

    # light cleaning for common fields
    if key in ["suburbs", "must_haves"] and isinstance(value, str):
        value = [v.strip() for v in value.split(",") if v.strip()]
    if key in ["budget_min", "budget_max"] and isinstance(value, str) and value.isdigit():
        value = int(value)

    answers[key] = value
    lead.buyer_answers = answers
    db.commit()

    return {"saved": True, "buyer_answers": answers}


@router.post("/{lead_id}/finalize")
def finalize_buyer(lead_id: UUID, db: Session = Depends(get_db)):
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(404, "Lead not found")
    if lead.lead_type != "buyer":
        raise HTTPException(400, "This endpoint is for buyer leads only")

    answers = lead.buyer_answers or {}

    # score + drafts using your existing free engine
    result = qualify_buyer(lead.full_name, answers)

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

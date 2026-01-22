from typing import Dict, Any

def _first_name(full_name: str) -> str:
    return (full_name.split()[0].strip() if full_name else "").title() or "there"

def script_for_task(task_type: str, lead: Dict[str, Any]) -> Dict[str, Any]:
    name = _first_name(lead.get("full_name", ""))
    suburbs = lead.get("suburbs") or []
    area = ", ".join(suburbs[:2]) if isinstance(suburbs, list) and suburbs else "your preferred area"
    score = (lead.get("score") or "").lower() or "warm"

    # Default scripts
    if task_type == "call":
        return {
            "goal": "Book an inspection time and confirm must-haves.",
            "steps": [
                "Call the lead immediately.",
                "Confirm timing (this weekend vs weekday).",
                "Confirm budget range and 2–3 must-haves.",
                "Offer 2 specific inspection time options.",
                "Close with next step: 'I’ll send options + book you in.'",
            ],
            "call_script": (
                f"Hi {name}, it’s Agent. Just following up on your enquiry.\n"
                f"I’ve got a couple of options around {area} that match what you want.\n"
                f"Are you free this weekend or during the week for an inspection?\n"
                f"Also quick check—are you comfortable in the {lead.get('budget_min','')}–{lead.get('budget_max','')} range and is parking still a must-have?"
            ),
            "sms_script": (
                f"Hi {name}, Agent here. Quick call today to lock an inspection time? "
                f"I’ve got options around {area}. What time suits? — Agent"
            ),
            "email_subject": "Quick call to book your inspection",
            "email_body": (
                f"Hi {name},\n\n"
                f"I’m following up on your enquiry. I can line up a couple of suitable options in {area}.\n"
                f"When are you available for an inspection—weekend or weekday?\n\n"
                f"— Agent"
            ),
        }

    if task_type == "send_matches":
        return {
            "goal": "Send 2–3 matching options and force a reply with a simple question.",
            "steps": [
                "Choose 2–3 listings that match beds/parking/budget/suburb.",
                "Send with short bullets (not long paragraphs).",
                "End with a forced-choice question: 'Which one should I book for you—A or B?'",
            ],
            "sms_script": (
                f"Hi {name}, I shortlisted 2–3 options around {area}. "
                f"Do you prefer to inspect this weekend or weekdays? — Agent"
            ),
            "call_script": (
                f"Hi {name}, it’s Agent. I’ve shortlisted a few matches around {area}. "
                f"Quick question—would you rather inspect weekend or weekday so I can book you in?"
            ),
            "email_subject": "Shortlist of properties to inspect",
            "email_body": (
                f"Hi {name},\n\n"
                f"I’ve shortlisted a few options around {area} based on your preferences.\n"
                f"If you tell me your preferred inspection day/time, I’ll book the best matches for you.\n\n"
                f"— Agent"
            ),
        }

    if task_type == "follow_up":
        urgency = "today" if score == "hot" else "this week"
        return {
            "goal": "Re-engage the lead and move them to the next step (inspection).",
            "steps": [
                "Send a short follow-up (don’t sound needy).",
                "Ask one direct question to get a reply.",
                "If no reply, schedule next follow-up.",
            ],
            "sms_script": (
                f"Hi {name}, just checking in—are you still looking around {area}? "
                f"If yes, I can book inspections {urgency}. — Agent"
            ),
            "call_script": (
                f"Hi {name}, it’s Agent. Just a quick check—are you still active in {area}? "
                f"If yes, I can line up inspections {urgency}."
            ),
            "email_subject": "Quick check-in on your property search",
            "email_body": (
                f"Hi {name},\n\n"
                f"Just checking in—are you still looking around {area}?\n"
                f"If you are, tell me your preferred inspection time and I’ll line up options.\n\n"
                f"— Agent"
            ),
        }

    if task_type == "inspection":
        return {
            "goal": "Confirm attendance and prevent no-shows.",
            "steps": [
                "Send confirmation message with address and time.",
                "Ask them to reply YES to confirm.",
                "Send reminder 2–3 hours before.",
            ],
            "sms_script": (
                f"Hi {name}, confirming your inspection. Please reply YES to confirm attendance. — Agent"
            ),
            "call_script": (
                f"Hi {name}, it’s Agent—just confirming your inspection time and making sure you’re still good to attend."
            ),
            "email_subject": "Inspection confirmation",
            "email_body": (
                f"Hi {name},\n\n"
                f"Confirming your inspection. Please reply to confirm your attendance.\n\n"
                f"— Agent"
            ),
        }

    # Fallback
    return {
        "goal": "Complete the task.",
        "steps": ["Review lead details", "Take next action", "Update lead + mark task done"],
        "sms_script": f"Hi {name}, just checking in. — A",
        "call_script": f"Hi {name}, it’s Agent calling.",
        "email_subject": "Follow-up",
        "email_body": f"Hi {name},\n\nJust following up.\n\n— Agent",
    }

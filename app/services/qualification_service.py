def score_buyer(a: dict) -> str:
    timeline = (a.get("timeline") or "").lower()
    finance = (a.get("finance_status") or "").lower()

    has_budget = a.get("budget_min") is not None or a.get("budget_max") is not None
    has_suburbs = bool(a.get("suburbs"))
    clear = has_budget and has_suburbs

    hot = clear and ("0-3" in timeline or "now" in timeline or "soon" in timeline) and ("pre" in finance)
    warm = clear and ("in progress" in finance or "3-6" in timeline or "6-12" in timeline)

    if hot: return "hot"
    if warm: return "warm"
    return "cold"

def next_action_buyer(score: str) -> str:
    if score == "hot":
        return "Call within 2 hours. Offer 2 inspection times and send 2–3 matching properties."
    if score == "warm":
        return "Send 2–3 options and ask preferred inspection day. Follow up tomorrow."
    return "Send a helpful shortlist request and follow up in 3–5 days."

def draft_sms(name: str, score: str, suburbs: list[str] | None) -> str:
    area = ", ".join(suburbs[:2]) if suburbs else "your preferred areas"
    if score == "hot":
        return f"Hi {name}, thanks for reaching out. I’ve got a couple of options around {area}. Are you free Sat or Sun for an inspection? — Agent"
    if score == "warm":
        return f"Hi {name}, I can share a shortlist around {area}. What day/time works best for an inspection this week? — Agent"
    return f"Hi {name}, happy to help. Share your must-haves + timing and I’ll shortlist options in {area}. — Agent"

def draft_email(name: str, score: str, suburbs: list[str] | None) -> str:
    area = ", ".join(suburbs[:3]) if suburbs else "your preferred areas"
    if score == "hot":
        return (
            f"Hi {name},\n\n"
            f"Thanks for your enquiry. I can line up a few strong options in {area}.\n"
            f"Are you available for an inspection this weekend? If you tell me which day suits, I’ll book you in.\n\n"
            f"— Agent"
        )
    if score == "warm":
        return (
            f"Hi {name},\n\n"
            f"Thanks for reaching out. I can share a shortlist of properties in {area} that match your needs.\n"
            f"What inspection day/time works best for you this week?\n\n"
            f"— Agent"
        )
    return (
        f"Hi {name},\n\n"
        f"Thanks for getting in touch. If you share your must-haves (beds, parking, budget range, and timing), I’ll shortlist a few options in {area}.\n\n"
        f"— Agent"
    )

def qualify_buyer(full_name: str, answers: dict) -> dict:
    score = score_buyer(answers)
    suburbs = answers.get("suburbs")

    summary = (
        f"Buyer lead ({score}). "
        f"Timeline: {answers.get('timeline')}. "
        f"Finance: {answers.get('finance_status')}. "
        f"Budget: {answers.get('budget_min')}–{answers.get('budget_max')}. "
        f"Areas: {suburbs}."
    )

    return {
        "score": score,
        "summary": summary,
        "next_action": next_action_buyer(score),
        "follow_up_sms": draft_sms(full_name, score, suburbs),
        "follow_up_email": draft_email(full_name, score, suburbs),
        "timeline": answers.get("timeline"),
        "finance_status": answers.get("finance_status"),
        "budget_min": answers.get("budget_min"),
        "budget_max": answers.get("budget_max"),
        "suburbs": suburbs,
    }

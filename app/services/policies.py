from app.core.config import settings

def decide_action(intent: str, confidence: float, missing_slots: list[str], safety_flags: list[str]) -> str:
    # Safety first
    if safety_flags:
        return "handover"

    # Social intents can be handled by dialog layer; here we nudge to clarify
    if intent in {"greeting", "goodbye", "thanks", "chitchat"}:
        return "ask_clarify"

    # Unknown or low confidence → clarify or handover
    if intent == "unknown":
        return "ask_clarify"
    if confidence < settings.intent_low_threshold:
        return "ask_clarify"

    # Route by intent + slot completeness
    if intent == "faq.info":
        return "answer_from_kb"
    if intent == "incident.create":
        return "create_ticket" if not missing_slots else "ask_clarify"
    if intent in {"ticket.status", "ticket.update"}:
        return "update_ticket" if not missing_slots else "ask_clarify"

    return "ask_clarify"

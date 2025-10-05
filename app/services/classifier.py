from typing import Dict, Any, Tuple, List
from app.services.lid import detect_language
from app.services.entity_rules import (
    extract_email, extract_phone, extract_ticket_id,
    map_service, infer_impact, infer_urgency
)

# --- Rule-based intent hints (seed; expand as you learn real data) ---
def rule_based_intent(text: str) -> Tuple[str, float]:
    t = text.lower()

    # explicit handover / human
    if any(w in t for w in ["agent", "human", "transfer", "speak to a human"]):
        return "handover.request", 0.90

    # ticket status/update patterns
    if ("status" in t or "statu" in t or "update" in t or "INC-" in t or "SR-" in t or "REQ-" in t):
        # we’ll refine via entities below (ticket_id detection)
        if "update" in t:
            return "ticket.update", 0.65
        return "ticket.status", 0.60

    # common problem / incident phrases
    if any(w in t for w in ["not working", "cannot", "can't", "down", "issue", "problem", "error", "failed"]):
        return "incident.create", 0.65

    # FAQ phrasing
    if any(w in t for w in ["how to", "guide", "reset", "steps", "help", "faq"]):
        return "faq.info", 0.60

    # greetings
    if any(w in t for w in ["hello", "hi", "ayubowan", "වන්න", "vanakkam", "வணக்கம்"]):
        return "greeting", 0.80

    return "unknown", 0.40

# --- Entity extraction / normalization ---
def extract_entities(text: str) -> Dict[str, Dict[str, Any]]:
    out: Dict[str, Dict[str, Any]] = {}

    email = extract_email(text)
    if email:
        out["email"] = {"value": email, "source": "regex"}

    phone = extract_phone(text)
    if phone:
        out["phone"] = {"value": phone, "source": "regex"}

    ticket = extract_ticket_id(text)
    if ticket:
        out["ticket_id"] = {"value": ticket, "source": "regex"}

    service = map_service(text)
    if service:
        out["service"] = {"value": service, "source": "dict"}

    impact = infer_impact(text)
    if impact:
        out["impact"] = {"value": impact, "source": "dict"}

    urgency = infer_urgency(text)
    if urgency:
        out["urgency"] = {"value": urgency, "source": "dict"}

    return out

# --- Slot rules (mirror docs/ontology.md) ---
def required_slots(intent: str) -> List[str]:
    if intent == "incident.create":
        return ["service", "description"]  # description often not in first turn (will be collected)
    if intent == "ticket.status":
        return ["ticket_id"]
    if intent == "ticket.update":
        return ["ticket_id", "update_text"]
    if intent == "faq.info":
        return ["query"]
    return []

# --- The main classify() used by the router ---
def classify(text: str, language_hint: str | None) -> Dict[str, Any]:
    lang = detect_language(text, language_hint)

    # 1) rule-based guess
    intent, conf = rule_based_intent(text)

    # 2) deterministic entities
    ents = extract_entities(text)

    # 3) simple ticket intent refinement
    if "ticket_id" in ents and intent in {"ticket.status", "unknown"}:
        intent, conf = "ticket.status", max(conf, 0.70)

    # 4) safety flags (seed list; expand later)
    safety = []
    lower = text.lower()
    if any(w in lower for w in ["suicide", "kill myself", "bomb", "explosive"]):
        safety.append("unsafe_content")

    # 5) compute missing slots
    must = required_slots(intent)
    missing = [s for s in must if s not in ents]

    return {
        "detected_language": lang,
        "intent": intent,
        "confidence": round(conf, 3),
        "entities": ents,
        "missing_slots": missing,
        "safety_flags": safety,
    }

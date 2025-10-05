from __future__ import annotations
from typing import Dict, Any, List, Tuple
from app.services.classifier import classify
from app.services.policies import decide_action
from app.services.content_loader import load_slots, load_copybook, load_quick_replies
from app.services import dialog_state as mem
from app.services.validators import (
    validate_service, validate_ticket, validate_email, validate_phone, validate_non_empty
)

VALIDATORS = {
    "service_dict": validate_service,
    "ticket_regex": validate_ticket,
    "email_regex": validate_email,
    "phone_lk": validate_phone,
    "non_empty": validate_non_empty,
}

SLOTS_CFG = load_slots()
QUICK = load_quick_replies()

def _resolve_copy(lang: str, key: str) -> str:
    return load_copybook(lang).get(key, key)

def _compute_missing(intent: str, slots: Dict[str, Any]) -> List[str]:
    req = [s["name"] for s in SLOTS_CFG.get(intent, {}).get("required", [])]
    return [r for r in req if r not in slots]

def _next_slot_to_ask(intent: str, slots: Dict[str, Any]) -> Dict[str, Any] | None:
    for spec in SLOTS_CFG.get(intent, {}).get("required", []):
        if spec["name"] not in slots:
            return spec
    return None

def _validate_slot(spec: Dict[str,Any], user_text: str) -> Tuple[bool, Any]:
    rule = spec.get("validate")
    if not rule:
        return (True, user_text.strip())
    fn = VALIDATORS.get(rule)
    val = fn(user_text) if fn else None
    return (val is not None, val)

def handle_turn(conversation_id: str, channel: str, user_text: str, language_hint: str | None) -> Dict[str, Any]:
    # 1) classify this turn
    cls = classify(user_text, language_hint)
    lang = cls["detected_language"]
    intent = cls["intent"]
    conf = cls["confidence"]

    # 2) load state
    st = mem.get(conversation_id)
    st.setdefault("intent", intent)
    st.setdefault("language", lang)
    st.setdefault("slots", {})
    st.setdefault("clarify_counts", {})
    st["last_user_text"] = user_text

    # if user changed intent clearly, reset slots for new flow
    if st["intent"] != intent and intent != "unknown":
        st["intent"] = intent
        st["slots"] = {}
        st["clarify_counts"] = {}

    # 3) merge any entities from this turn into slots
    ents = cls["entities"]
    if "service" in ents and "service" not in st["slots"]:
        st["slots"]["service"] = ents["service"]["value"]
    if "ticket_id" in ents and "ticket_id" not in st["slots"]:
        st["slots"]["ticket_id"] = ents["ticket_id"]["value"]
    if "email" in ents and "email" not in st["slots"]:
        st["slots"]["email"] = ents["email"]["value"]
    if "phone" in ents and "phone" not in st["slots"]:
        st["slots"]["phone"] = ents["phone"]["value"]

    # 4) decide action now
    missing = _compute_missing(st["intent"], st["slots"])
    action = decide_action(st["intent"], conf, missing, cls["safety_flags"])
    st["action_recommendation"] = action  # <- keep track for confirm step later

    # --- If ticket path or missing slots ---
    if action in {"create_ticket", "update_ticket"} or missing:
        pending = _next_slot_to_ask(st["intent"], st["slots"])
        if pending:
            ok, val = _validate_slot(pending, user_text)
            if ok and st.get("asked_for") == pending["name"]:
                st["slots"][pending["name"]] = val
                st["asked_for"] = None
                missing = _compute_missing(st["intent"], st["slots"])
                pending = _next_slot_to_ask(st["intent"], st["slots"])

        if pending:
            st["asked_for"] = pending["name"]
            ask_key = pending.get("ask_key", f"ask_{pending['name']}")
            prompt = _resolve_copy(st["language"], ask_key)
            quick = []
            qsrc = pending.get("quick_replies_from")
            if qsrc and qsrc in QUICK:
                quick = QUICK[qsrc]
            return {
                "detected_language": st["language"],
                "intent": st["intent"],
                "confidence": conf,
                "message_type": "ask",
                "prompt": prompt,
                "quick_replies": quick,
                "slots": st["slots"],
                "missing_slots": missing,
                "action_recommendation": None,
            }

        # confirm step
        confirm_key = SLOTS_CFG.get(st["intent"], {}).get("confirm_key", "confirm")
        summary = _resolve_copy(st["language"], confirm_key)
        for k, v in st["slots"].items():
            summary = summary.replace("{"+k+"}", str(v))
        return {
            "detected_language": st["language"],
            "intent": st["intent"],
            "confidence": conf,
            "message_type": "confirm",
            "prompt": summary,
            "quick_replies": ["Continue", "Change"],
            "slots": st["slots"],
            "missing_slots": [],
            "action_recommendation": action,
        }

    # --- RAG path ---
    if action == "answer_from_kb":
        st["action_recommendation"] = "answer_from_kb"
        return {
            "detected_language": st["language"],
            "intent": st["intent"],
            "confidence": conf,
            "message_type": "route",
            "prompt": "Searching knowledge base…",
            "quick_replies": [],
            "slots": st["slots"],
            "missing_slots": [],
            "action_recommendation": "answer_from_kb",
        }

    # --- handover path ---
    if action == "handover":
        st["action_recommendation"] = "handover"
        return {
            "detected_language": st["language"],
            "intent": st["intent"],
            "confidence": conf,
            "message_type": "handover",
            "prompt": _resolve_copy(st["language"], "handover_msg"),
            "quick_replies": [],
            "slots": st["slots"],
            "missing_slots": [],
            "action_recommendation": "handover",
        }

    # --- default clarify ---
    st["action_recommendation"] = "ask_clarify"
    return {
        "detected_language": st["language"],
        "intent": st["intent"],
        "confidence": conf,
        "message_type": "ask",
        "prompt": _resolve_copy(st["language"], "clarify_low_confidence"),
        "quick_replies": ["incident", "ticket status", "faq"],
        "slots": st["slots"],
        "missing_slots": _compute_missing(st["intent"], st["slots"]),
        "action_recommendation": "ask_clarify",
    }

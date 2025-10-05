from __future__ import annotations
from typing import Dict, Any
from collections import defaultdict

# conversation_id -> state dict
_STATE: Dict[str, Dict[str, Any]] = defaultdict(dict)

def get(conv_id: str) -> Dict[str, Any]:
    st = _STATE[conv_id]
    st.setdefault("intent", "unknown")
    st.setdefault("language", "en")
    st.setdefault("slots", {})
    st.setdefault("clarify_counts", {})
    st.setdefault("action_recommendation", None)
    st.setdefault("ticket_id", None)
    st.setdefault("transcript", [])  # optional: store last few turns
    return st

def reset(conv_id: str) -> None:
    if conv_id in _STATE:
        del _STATE[conv_id]

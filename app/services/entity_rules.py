# app/services/entity_rules.py
from __future__ import annotations
import re
from typing import Optional, Dict
import phonenumbers

EMAIL_RE = re.compile(r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}", re.I)
TICKET_RE = re.compile(r"\b(?:INC|SR|REQ)-?\d{3,10}\b", re.I)

# Canonical services and common aliases. Extend to your environment.
SERVICE_ALIASES: Dict[str, tuple[str, ...]] = {
    "vpn": ("vpn", "openvpn", "anyconnect", "ipsec"),
    "email": ("email", "mail", "outlook", "owa", "password reset"),
    "network": ("network", "wifi", "wi-fi", "lan", "wan", "internet"),
    "identity": ("ad", "active directory", "login", "sso", "password"),
    "endpoint": ("laptop", "pc", "desktop", "antivirus", "edr", "mde"),
}

IMPACT_CUES = {
    "high": ("outage", "cannot", "can't", "not working", "down", "urgent"),
    "medium": ("intermittent", "slow", "unstable"),
    "low": ("minor", "question", "how to", "query"),
}

URGENCY_CUES = {
    "high": ("urgent", "asap", "immediately", "today"),
    "medium": ("soon", "this week"),
    "low": ("whenever", "later"),
}

def extract_email(text: str) -> Optional[str]:
    m = EMAIL_RE.search(text)
    return m.group(0) if m else None

def extract_phone(text: str, region: str = "LK") -> Optional[str]:
    """Return E.164 normalized number if found; else None."""
    try:
        for m in phonenumbers.PhoneNumberMatcher(text, region):
            return phonenumbers.format_number(m.number, phonenumbers.PhoneNumberFormat.E164)
    except Exception:
        pass
    return None

def extract_ticket_id(text: str) -> Optional[str]:
    m = TICKET_RE.search(text)
    return m.group(0).upper() if m else None

def map_service(text: str) -> Optional[str]:
    low = text.lower()
    for canonical, variants in SERVICE_ALIASES.items():
        if any(v in low for v in variants):
            return canonical
    return None

def infer_impact(text: str) -> Optional[str]:
    low = text.lower()
    for lvl, cues in IMPACT_CUES.items():
        if any(c in low for c in cues):
            return lvl
    return None

def infer_urgency(text: str) -> Optional[str]:
    low = text.lower()
    for lvl, cues in URGENCY_CUES.items():
        if any(c in low for c in cues):
            return lvl
    return None

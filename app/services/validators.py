from __future__ import annotations
from typing import Optional
from app.services.entity_rules import (
    map_service, extract_ticket_id, extract_email, extract_phone,
)

def validate_service(text: str) -> Optional[str]:
    return map_service(text)

def validate_ticket(text: str) -> Optional[str]:
    return extract_ticket_id(text)

def validate_email(text: str) -> Optional[str]:
    return extract_email(text)

def validate_phone(text: str) -> Optional[str]:
    return extract_phone(text)

def validate_non_empty(text: str) -> Optional[str]:
    v = text.strip()
    return v if len(v) > 2 else None

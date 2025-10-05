from __future__ import annotations
from typing import Dict, Any
from app.schemas.ticket import TicketCreatePayload, TicketAppendPayload

def build_create_payload(
    *, channel: str, conversation_id: str, language: str, slots: Dict[str, Any], summary_fallback: str
) -> TicketCreatePayload:
    return TicketCreatePayload(
        channel=channel,
        conversation_id=conversation_id,
        requester={"email": slots.get("email"), "phone": slots.get("phone")},
        summary=summary_fallback[:120],
        description=slots.get("description") or summary_fallback,
        service=slots.get("service", "unknown"),
        impact=slots.get("impact"),
        urgency=slots.get("urgency"),
        custom_fields={"language": language},
        attachments=[],
    )

def build_append_payload(*, ticket_id: str, text: str, author: str = "user") -> TicketAppendPayload:
    return TicketAppendPayload(ticket_id=ticket_id, author=author, text=text, metadata={})

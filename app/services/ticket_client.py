from __future__ import annotations
import os, time, uuid, httpx
from typing import Dict, Any
from app.core.config import settings
from app.schemas.ticket import (
    TicketCreatePayload, TicketCreateResult,
    TicketAppendPayload, TicketAppendResult, TicketStatusResult
)

def _trace() -> str:
    return str(uuid.uuid4())

class TicketAgentClient:
    def __init__(self):
        self.mode = settings.ticket_agent_mode.lower().strip()

    # ---- CREATE ----
    def create(self, payload: TicketCreatePayload) -> TicketCreateResult:
        trace_id = _trace()
        if self.mode == "http" and settings.ticket_agent_base_url:
            try:
                url = f"{settings.ticket_agent_base_url.rstrip('/')}/v1/tickets"
                headers = {
                    "Authorization": f"Bearer {settings.ticket_agent_token}" if settings.ticket_agent_token else "",
                    "X-Trace-Id": trace_id,
                    "Content-Type": "application/json",
                }
                with httpx.Client(timeout=3.0) as client:
                    r = client.post(url, json=payload.dict(), headers=headers)
                r.raise_for_status()
                data = r.json()
                return TicketCreateResult(
                    accepted=True,
                    ticket_id=data.get("ticket_id"),
                    priority=data.get("priority"),
                    sla=data.get("sla"),
                    mode="http",
                    trace_id=trace_id,
                )
            except Exception:
                # degrade to dry_run on any error
                pass

        # dry-run response (no external call)
        return TicketCreateResult(
            accepted=True,
            ticket_id=None,
            priority=None,
            sla=None,
            mode="dry_run",
            trace_id=trace_id,
        )

    # ---- APPEND ----
    def append(self, payload: TicketAppendPayload) -> TicketAppendResult:
        trace_id = _trace()
        if self.mode == "http" and settings.ticket_agent_base_url:
            try:
                url = f"{settings.ticket_agent_base_url.rstrip('/')}/v1/tickets/{payload.ticket_id}/messages"
                headers = {
                    "Authorization": f"Bearer {settings.ticket_agent_token}" if settings.ticket_agent_token else "",
                    "X-Trace-Id": trace_id,
                    "Content-Type": "application/json",
                }
                with httpx.Client(timeout=3.0) as client:
                    r = client.post(url, json=payload.dict(), headers=headers)
                r.raise_for_status()
                data = r.json()
                return TicketAppendResult(
                    accepted=bool(data.get("accepted", True)),
                    message_id=data.get("message_id"),
                    mode="http",
                    trace_id=trace_id,
                )
            except Exception:
                pass

        return TicketAppendResult(accepted=True, message_id=None, mode="dry_run", trace_id=trace_id)

    # ---- STATUS ----
    def status(self, ticket_id: str) -> TicketStatusResult:
        trace_id = _trace()
        if self.mode == "http" and settings.ticket_agent_base_url:
            try:
                url = f"{settings.ticket_agent_base_url.rstrip('/')}/v1/tickets/{ticket_id}/status"
                headers = {
                    "Authorization": f"Bearer {settings.ticket_agent_token}" if settings.ticket_agent_token else "",
                    "X-Trace-Id": trace_id,
                }
                with httpx.Client(timeout=3.0) as client:
                    r = client.get(url, headers=headers)
                r.raise_for_status()
                data = r.json()
                return TicketStatusResult(
                    ticket_id=data.get("ticket_id", ticket_id),
                    state=data.get("state", "Unknown"),
                    assignee=data.get("assignee"),
                    last_update_at=data.get("last_update_at"),
                    sla=data.get("sla"),
                    mode="http",
                    trace_id=trace_id,
                )
            except Exception:
                pass

        # dry-run canned status
        return TicketStatusResult(
            ticket_id=ticket_id,
            state="Received",
            assignee=None,
            last_update_at=None,
            sla=None,
            mode="dry_run",
            trace_id=trace_id,
        )

from __future__ import annotations
from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional, Dict, Any
from app.services import dialog_state as mem
from app.services.ticket_client import TicketAgentClient
from app.services.payload_builder import build_create_payload, build_append_payload
from app.schemas.ticket import TicketCreateResult, TicketAppendResult, TicketStatusResult

router = APIRouter(prefix="/v1/route", tags=["route"])

class RouteCreateRequest(BaseModel):
    conversation_id: str
    channel: str
    language: str
    summary_fallback: str = "User reported an issue via chat."

@router.post("/ticket/create", response_model=TicketCreateResult)
def create_ticket_route(body: RouteCreateRequest):
    st = mem.get(body.conversation_id)
    slots = st.get("slots", {})
    payload = build_create_payload(
        channel=body.channel,
        conversation_id=body.conversation_id,
        language=body.language,
        slots=slots,
        summary_fallback=body.summary_fallback,
    )
    client = TicketAgentClient()
    return client.create(payload)

class RouteAppendRequest(BaseModel):
    ticket_id: str
    text: str
    author: str = "user"

@router.post("/ticket/append", response_model=TicketAppendResult)
def append_ticket_route(body: RouteAppendRequest):
    client = TicketAgentClient()
    return client.append(build_append_payload(ticket_id=body.ticket_id, text=body.text, author=body.author))

class RouteStatusRequest(BaseModel):
    ticket_id: str

@router.post("/ticket/status", response_model=TicketStatusResult)
def status_ticket_route(body: RouteStatusRequest):
    client = TicketAgentClient()
    return client.status(ticket_id=body.ticket_id)

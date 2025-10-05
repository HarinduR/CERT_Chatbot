from __future__ import annotations
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field

class TicketCreatePayload(BaseModel):
    source: str = "chat"
    channel: str
    conversation_id: str
    requester: Dict[str, Optional[str]] = Field(default_factory=dict)  # {email, phone}
    summary: str
    description: str
    service: str
    impact: Optional[str] = None
    urgency: Optional[str] = None
    custom_fields: Dict[str, Any] = Field(default_factory=dict)        # e.g., {"language": "si"}
    attachments: List[Dict[str, Any]] = Field(default_factory=list)

class TicketCreateResult(BaseModel):
    accepted: bool
    ticket_id: Optional[str] = None
    priority: Optional[str] = None
    sla: Optional[Dict[str, Any]] = None
    mode: str
    trace_id: str

class TicketAppendPayload(BaseModel):
    ticket_id: str
    author: str  # "user" | "bot"
    text: str
    metadata: Dict[str, Any] = Field(default_factory=dict)

class TicketAppendResult(BaseModel):
    accepted: bool
    message_id: Optional[str] = None
    mode: str
    trace_id: str

class TicketStatusResult(BaseModel):
    ticket_id: str
    state: str
    assignee: Optional[str] = None
    last_update_at: Optional[str] = None
    sla: Optional[Dict[str, Any]] = None
    mode: str
    trace_id: str

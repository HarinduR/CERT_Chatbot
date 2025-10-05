# app/schemas/chat.py
from __future__ import annotations
from typing import Optional, Dict, Any, Literal
from pydantic import BaseModel, Field, constr
from typing import List
from app.schemas.nlu import Language, IntentName, EntityField


Channel = Literal["web", "whatsapp", "telegram"]
BotMsgType = Literal["ask", "confirm", "route", "handover"]

class ChatClassifyRequest(BaseModel):
    conversation_id: constr(strip_whitespace=True, min_length=1)
    channel: Channel = Field(..., description="Source channel")
    text: constr(strip_whitespace=True, min_length=1)
    language_hint: Optional[Literal["auto", "en", "si", "ta"]] = "auto"
    user_id: Optional[str] = None
    timestamp: Optional[str] = Field(
        default=None, description="ISO8601 naive or UTC e.g. 2025-10-04T12:34:56Z"
    )
    context_refs: Optional[Dict[str, Any]] = Field(
        default=None, description="e.g., {'ticket_id': 'INC-12345'}"
    )

class ChatClassifyResponse(BaseModel):
    conversation_id: str
    detected_language: Language
    intent: IntentName
    confidence: float = Field(..., ge=0, le=1)
    entities: Dict[str, EntityField]
    missing_slots: list[str]
    safety_flags: list[str]
    action_recommendation: Literal[
        "ask_clarify", "answer_from_kb", "create_ticket", "update_ticket", "handover"
    ]
    metadata: Dict[str, Any] = Field(default_factory=dict)

class Citation(BaseModel):
    id: str
    title: str
    url: str
    section: str | None = None

class ChatAnswerResponse(BaseModel):
    conversation_id: str
    detected_language: Language
    intent: IntentName
    confidence: float
    action_recommendation: Literal[
        "answer_from_kb", "create_ticket", "update_ticket", "ask_clarify", "handover"
    ]
    # Only populated when action=answer_from_kb and policy passes
    answer: str | None = None
    citations: List[Citation] | None = None
    # Populated when RAG returns no-answer or policy fails threshold
    no_answer: bool = False
    reason: str | None = None
    metadata: Dict[str, Any] = Field(default_factory=dict)

class ChatTurnRequest(BaseModel):
    conversation_id: str
    channel: Literal["web", "whatsapp", "telegram"]
    text: str                                  # user text this turn
    language_hint: Optional[Literal["auto","en","si","ta"]] = "auto"
    user_id: Optional[str] = None

class ChatTurnResponse(BaseModel):
    conversation_id: str
    detected_language: Language
    intent: IntentName
    confidence: float
    message_type: BotMsgType                   # ask | confirm | route | handover
    prompt: str                                # what the bot will say this turn
    quick_replies: List[str] = []              # optional chips for the user
    slots: Dict[str, Any] = Field(default_factory=dict)           # captured values
    missing_slots: List[str] = Field(default_factory=list)
    action_recommendation: Optional[Literal[
        "answer_from_kb","create_ticket","update_ticket","ask_clarify","handover"
    ]] = None                                  # only when message_type == "route"
    metadata: Dict[str, Any] = Field(default_factory=dict)

class ChatConfirmRequest(BaseModel):
    conversation_id: str
    channel: Literal["web", "whatsapp", "telegram"]
    choice: Literal["Continue", "Change"] = "Continue"   # user clicked/typed

class ChatConfirmResponse(BaseModel):
    conversation_id: str
    detected_language: Language
    intent: IntentName
    message_type: Literal["final", "ask", "route"]
    prompt: str
    action_performed: Optional[Literal[
        "create_ticket","update_ticket","answer_from_kb","none"
    ]] = None
    data: Dict[str, Any] = Field(default_factory=dict)   # e.g., {ticket_id: "..."}

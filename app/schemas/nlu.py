# app/schemas/nlu.py
from __future__ import annotations
from typing import Optional, Dict, Literal
from pydantic import BaseModel, Field, constr

# Supported languages (mirror your docs)
Language = Literal["en", "si", "ta"]

# Canonical intent names (keep in sync with docs/ontology.md)
IntentName = Literal[
    "incident.create",
    "ticket.status",
    "ticket.update",
    "faq.info",
    "handover.request",
    "greeting",
    "goodbye",
    "thanks",
    "chitchat",
    "unknown",
]

class EntityField(BaseModel):
    """Normalized entity with provenance (regex|dict|llm) and optional confidence."""
    value: constr(strip_whitespace=True, min_length=1)
    source: Literal["regex", "dict", "llm"] = Field(
        ..., description="How we extracted this entity"
    )
    confidence: Optional[float] = Field(
        default=None, ge=0, le=1, description="If produced by an LLM or scorer"
    )

# This is the **internal** NLU result your services return to the router.
class NLUResult(BaseModel):
    detected_language: Language
    intent: IntentName
    confidence: float = Field(..., ge=0, le=1)
    entities: Dict[str, EntityField] = Field(default_factory=dict)
    missing_slots: list[str] = Field(default_factory=list)
    safety_flags: list[str] = Field(default_factory=list)

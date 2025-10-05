# Vision & Scope

## Problem this component solves
Provide a reliable “brain” that:
- Understands user messages in Sinhala/Tamil/English.
- Classifies intent, extracts entities, fills required slots.
- Routes to the right next step (RAG, Ticketing, Handover) per policy.
- Preserves context and produces audit/analytics signals.

## In scope
- Language detection and mirrored responses.
- Intent/Entity extraction (LLM-assisted + deterministic guards).
- Slot-filling dialog and confirmation step.
- Routing decisions: `answer_from_kb | create_ticket | update_ticket | handover`.
- Safety/PII guardrails and observability.

## Out of scope (handled by other services)
- KB indexing/retrieval (RAG service).
- Ticket CRUD & transcript storage (Ticketing Agent).
- SLA timers, escalations & dashboards (SLA/Events service).
- Channel adapters (web/WhatsApp/Telegram).

## Success criteria
- ≥90% overall intent accuracy on curated set; ≥85% per language.
- Grounded answers require citations (else escalate).
- Handover within 1 second of decision.
- p50 bot response ≤ 1.5s (no heavy external calls).

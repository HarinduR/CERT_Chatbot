# Contracts — Messages & API Shapes

> This file documents **payloads** for the Chat Orchestrator only.

## Inbound message (Channel → Orchestrator)
```json
{
  "conversation_id": "c-123",
  "user_id": "u-optional",
  "channel": "web | whatsapp | telegram",
  "text": "free text",
  "timestamp": "2025-10-04T12:34:56Z",
  "language_hint": "auto | en | si | ta",
  "context_refs": { "ticket_id": "INC-10452" }
}

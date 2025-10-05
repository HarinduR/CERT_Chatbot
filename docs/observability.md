# Observability — Logs, Metrics, Traces

## Logs (JSON line per turn)
- Keys: `ts, conversation_id, channel, language, intent, confidence, missing_slots, decision, latency_ms`
- PII masking: redact `email`, `phone`

## Metrics (Prometheus-friendly)
- `orchestrator_first_response_time_ms` (histogram)
- `orchestrator_intent_count{intent,language,channel}`
- `orchestrator_clarification_rate`
- `orchestrator_handover_rate{reason}`
- `orchestrator_unknown_rate`
- `orchestrator_external_latency_ms{target=rag|ticketing}`

## Traces
- One trace id per turn: `classify → collect → route → external → reply`

## Dashboards (minimum)
- Today’s volume by intent/language
- FRT p50/p95
- Clarification & handover rates
- Top services/issues

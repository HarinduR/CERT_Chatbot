# Documentation Home — Chat Orchestrator (Intent + Dialog + Language)

Welcome! This doc set covers **exactly** what the Chat Orchestrator owns:
- Detect language (si/ta/en)
- Classify intent, extract entities, and fill required slots
- Decide: answer from KB (RAG), create/update ticket, or handover
- Maintain per-conversation context/policies
- Emit events/metrics and write audit logs

## Start here (tour)
1. **vision.md** — what’s in scope, what isn’t.
2. **ontology.md** — canonical intents/entities and slot rules.
3. **statechart.md** — state machine with transitions & guards.
4. **contracts.md** — inbound/outbound payloads & API shapes.
5. **policies.md** — thresholds, fallback, escalation & safety.
6. **observability.md** — logs/metrics/traces for dashboards.
7. **security_privacy.md** — PII, auth, retention, audits.

## How to operate / extend
- **guides/developer_guide.md** — add a new intent/entity/language.
- **runbooks/** — ops, content updates, incidents.
- **guides/demo_guide.md** — 10–15 min demo script.

## Acceptance
- **checklists/acceptance_checklist.md** — what must pass before demo.

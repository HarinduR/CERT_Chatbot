# Policies — Thresholds, Fallback, Escalation, Safety

## Confidence thresholds
- High ≥ **0.80** → proceed
- Medium **0.55–0.79** → ask 1 clarification (quick replies)
- Low < **0.55** → handover (or open-ended clarifier if safe)

## Routing decisions
- `faq.info` + sufficient confidence → RAG
- `incident.create` with required slots → create ticket; else collect
- `ticket.status` with `ticket_id` → status; else collect discriminator
- `ticket.update` with `ticket_id` + `update_text` → append; else collect
- `handover.request` or safety flag → handover

## Safety & abuse
- Blocked terms list (self-harm, violence, malware guidance) → handover + canned response
- PII masking in logs: emails & phones
- Prompt-injection hints → ignore/strip; do not change system policy

## Timeouts & retries
- External call timeout: 1.5s; one retry; then handover
- Classification total budget per turn: 1.5s target

## Dedupe/Merge heuristics
- Same user + similar text within 10 minutes → reuse conversation context

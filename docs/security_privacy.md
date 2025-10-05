# Security & Privacy

## AuthN/Z
- Inbound webhooks protected by JWT (aud: orchestrator, iss: channel-gateway)
- Least privilege: bot cannot close tickets

## PII
- Detect & mask in logs: `email`, `phone`
- Store PII only in ticket payloads (not general analytics)

## Transport & storage
- TLS 1.2+ in transit
- Secrets in env/secret store (no commits)
- Audit table: `who=bot`, `what=decision`, `why=policy`, `inputs_hash`, `timestamp`

## Retention
- Logs: 30–90 days (per policy)
- Conversation state: retained until ticket closure + grace period

## Abuse & safety
- Immediate handover on abuse/sensitive requests; show approved canned response

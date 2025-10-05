# Demo Guide (10–15 minutes)

## Flow 1 — Sinhala: New incident → ticket create
- User: WFH VPN not connecting
- Bot: detect si → collect service/description → suggest KB → user insists → create ticket
- Show: ticket ID, SLA note; log line & metrics increment

## Flow 2 — English: FAQ deflection
- User: How to reset email password?
- Bot: RAG answer + citation; no ticket
- Show: DEFLECTED event, dashboard counter

## Flow 3 — Tamil: Status check
- User provides `INC-####`; bot shows status, asks to add info

## Flow 4 — Complex → handover
- Security-sensitive text triggers HANDOVER; agent continues thread

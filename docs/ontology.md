# Ontology — Intents, Entities, Slot Rules

## Supported languages
- si (Sinhala), ta (Tamil), en (English)

## Intents (v1)
- `incident.create` — report a new issue
- `ticket.status` — check ticket status
- `ticket.update` — add info/attachment to an existing ticket
- `faq.info` — general/FAQ question
- `handover.request` — user asks for a human
- `greeting`, `goodbye`, `thanks`, `chitchat`
- `unknown` — fallback when not confident

## Entities (canonical)
- `email`, `phone`, `service`, `impact`, `urgency`, `asset_id`, `location`, `ticket_id`, `description`, `update_text`, `language`

## Slot rules (required → optional)
- `incident.create` → required: `service`, `description`; optional: `impact`, `urgency`, `email`/`phone`
- `ticket.status` → required: `ticket_id` (else fallback: `email` or `phone` + timeframe)
- `ticket.update` → required: `ticket_id`, `update_text`
- `faq.info` → required: `query` (use user text)

## Examples (per language)
Provide 10–20 example utterances per intent in si/ta/en in `/data/utterances/`.

## Controlled vocabularies
- `service`: vpn, email, network, identity, endpoint, etc. (maintain in `/data/entities/services.csv`)
- `impact/urgency`: map keywords → {low, medium, high}

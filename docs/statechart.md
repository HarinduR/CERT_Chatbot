
---

## `docs/statechart.md`
```md
# State Machine — Chat Orchestrator

## States
1. **welcome** — greet + show quick actions
2. **classify** — detect language, intent, entities (apply thresholds)
3. **collect** — ask for missing required slots (per intent)
4. **confirm** — restate understanding; allow correction
5. **route** — RAG | Ticketing | Handover
6. **handover_wait** — bot pauses, agent continues
7. **end** — summary/CSAT (optional)

## Transitions & Guards
- welcome → classify (on first message)
- classify → collect (if required slots missing)
- classify → route (if slots satisfied AND confidence ≥ high-threshold)
- any → handover_wait (user asks / safety flag / repeated low confidence)
- collect ↔ confirm (until user confirms)
- confirm → route (on accept)
- route → end (after action success, or defer to next module)

## Loop breakers
- Max 2 clarifications per slot → offer handover.

## Exit actions
- From classify: write audit log (intent, confidence, entities)
- From route: emit analytics event (action taken)
- Into handover_wait: emit HANDOVER_TRIGGERED, pause bot replies

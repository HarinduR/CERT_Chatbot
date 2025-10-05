# Developer Guide — Extending the Orchestrator

## Add a new intent
1. Update `ontology.md` (definition + examples).
2. Add slot rules (required/optional).
3. Extend rule-based hints (keywords) and entity guards if needed.
4. Update clarifying prompts in copybook (si/ta/en).
5. Add acceptance tests in `/tests/acceptance/`.

## Add a new entity
1. Define canonical name + normalization (regex/dict).
2. Add to entity extraction rules.
3. Update slot rules & copybook prompts.
4. Ensure logs/PII policy covers it if sensitive.

## Add a new language
1. Add detector confirmation rules.
2. Provide copybook in the new language (welcome/clarify/confirm).
3. Update examples in `/data/utterances/`.
4. Validate numerals/dates/ticket formats render correctly.

## Change thresholds / policies
Edit `policies.md`, then bump env vars if wired (`INTENT_*_THRESHOLD`).

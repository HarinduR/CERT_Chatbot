# Ops Runbook

## Deploy (dev)
- Set `.env`, run `uvicorn app.main:app --reload --port 8000`

## Config flags
- `ENABLE_LLM=true|false`, thresholds, default language

## Rotate keys
- Update secret store → restart orchestrator

## Rollback
- Redeploy previous container hash; configs are backward compatible

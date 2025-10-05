# Troubleshooting

- **All intents going to `unknown`**  
  Check thresholds in `policies.md`; confirm language detector isn’t misclassifying.

- **Phones/emails leaking in logs**  
  Verify PII masker is enabled; use redaction tests.

- **Latency spikes**  
  Reduce external timeouts; cache common prompts; handover on repeated timeouts.

- **Duplicate status requests**  
  Enforce ticket ID regex; if missing, collect discriminator (email/phone).

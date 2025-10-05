from __future__ import annotations
from typing import Optional, List
import os

class LLMClient:
    """
    Gemini-backed summarizer. If disabled or errors, returns None so callers
    can fall back to the rule-based generator.
    """
    def __init__(self, enabled: bool, provider: str, model: str, api_key: Optional[str]):
        self.enabled = enabled and provider == "gemini" and bool(api_key)
        self.provider = provider
        self.model = model
        self.api_key = api_key

        # Lazy init to keep startup fast
        self._client = None
        self._safety_settings = [
            # keep defaults; add stricter categories if needed
        ]

    def _ensure_client(self):
        if self._client is None and self.enabled:
            import google.generativeai as genai
            genai.configure(api_key=self.api_key)
            self._client = genai.GenerativeModel(self.model)

    def summarize(self, *, lang: str, query: str, chunks: List[str]) -> Optional[str]:
        if not self.enabled:
            return None
        try:
            self._ensure_client()
            if not self._client:
                return None

            # Constrained prompt: answer ONLY from chunks; otherwise say NO_ANSWER.
            system = (
                "You are a careful support assistant. "
                "Use ONLY the provided context to answer. "
                "If the context is insufficient, reply exactly: NO_ANSWER."
            )
            user = (
                f"Language: {lang}\n"
                f"Query: {query}\n\n"
                "Context (do not invent beyond this):\n"
                + "\n\n---\n\n".join(chunks[:3]) +
                "\n\nTask: Produce 3–6 short numbered steps in the given language. "
                "Keep it concise, procedural, and grounded."
            )

            resp = self._client.generate_content(
                contents=[{"role":"user","parts":[{"text": system + "\n\n" + user}]}],
                generation_config={"temperature": 0.2, "max_output_tokens": 260},
                safety_settings=self._safety_settings,
            )
            text = (resp.text or "").strip()
            if not text or text == "NO_ANSWER":
                return None
            return text
        except Exception:
            # On quota/timeouts/safety blocks, fall back gracefully
            return None

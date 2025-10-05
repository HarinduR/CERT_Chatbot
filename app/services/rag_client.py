# from __future__ import annotations
# from typing import Any, Dict, List
# import time
#
# class RAGClient:
#     """
#     Mock RAG client.
#     Replace with a real HTTP call to your RAG service later.
#     """
#
#     PASSWORD_KEYWORDS = {
#         "en": ("password reset", "reset password", "forgot password"),
#         "si": ("ප්‍රවේශම පූනර්", "password reset", "මුරපදය යළි", "මුරපදය reset"),
#         "ta": ("password reset", "கடவுச்சொல்", "reset செய்ய", "மறந்த கடவுச்சொல்")
#     }
#
#     def __init__(self):
#         pass
#
#     def answer(self, *, conversation_id: str, query_text: str, lang: str,
#                top_k: int = 4, context: Dict[str, Any] | None = None) -> Dict[str, Any]:
#         t0 = time.perf_counter()
#         low = query_text.lower()
#
#         # --- Mock behavior:
#         # If the query looks like a password-reset question in any language,
#         # return a canned grounded answer with one citation. Otherwise, "no-answer".
#         looks_like_password = False
#         for kws in self.PASSWORD_KEYWORDS.values():
#             if any(k in low for k in kws):
#                 looks_like_password = True
#                 break
#
#         if looks_like_password:
#             ans = {
#                 "answer": {
#                     "en": "1) Go to portal.example.lk → 'Forgot Password'\n2) Enter your email\n3) Check the OTP and set a new password\n4) If it fails, contact the Service Desk.",
#                     "si": "1) portal.example.lk වෙත යන්න → 'Forgot Password'\n2) ඔබේ email යොදන්න\n3) OTP පරීක්ෂා කර නව මුරපදයක් සකසන්න\n4) අපහසුතා තිබේ නම් Service Desk අමතන්න.",
#                     "ta": "1) portal.example.lk → 'Forgot Password'\n2) உங்கள் email கொடுங்கள்\n3) OTP சரிபார்த்து புதிய கடவுச்சொல் அமைக்கவும்\n4) இயலாவிட்டால் Service Desk-ஐ தொடர்புகொள்ளவும்."
#                 }.get(lang, "Follow the password reset guide in the KB."),
#                 "citations": [
#                     {
#                         "id": "KB-34",
#                         "title": "Email Password Reset",
#                         "url": "https://kb.example.lk/email-password-reset",
#                         "section": "Steps"
#                     }
#                 ],
#                 "confidence": 0.78,
#                 "metadata": {
#                     "retrieval_latency_ms": 120,
#                     "top_k": top_k,
#                     "index_version": "v1"
#                 }
#             }
#         else:
#             ans = {
#                 "answer": "",
#                 "citations": [],
#                 "confidence": 0.0,
#                 "metadata": {
#                     "retrieval_latency_ms": 90,
#                     "top_k": top_k,
#                     "index_version": "v1"
#                 }
#             }
#
#         ans["metadata"]["total_latency_ms"] = int((time.perf_counter() - t0) * 1000)
#         return ans


from __future__ import annotations
from typing import Any, Dict
import time
from rag.engine import get_engine

class RAGClient:
    """Local RAG client backed by TF-IDF char n-gram index."""
    def answer(self, *, conversation_id: str, query_text: str, lang: str,
               top_k: int = 4, context: Dict[str, Any] | None = None) -> Dict[str, Any]:
        t0 = time.perf_counter()
        eng = get_engine()
        ans = eng.answer(query_text=query_text, lang=lang, top_k=top_k)
        ans.metadata["retrieval_latency_ms"] = int((time.perf_counter() - t0) * 1000)
        return {
            "answer": ans.answer,
            "citations": ans.citations,
            "confidence": ans.confidence,
            "metadata": ans.metadata
        }

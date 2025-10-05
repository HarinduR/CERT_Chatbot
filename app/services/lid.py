# app/services/lid.py
from __future__ import annotations
from typing import Optional, Literal

Language = Literal["en", "si", "ta"]

SI_RANGE = (0x0D80, 0x0DFF)  # Sinhala
TA_RANGE = (0x0B80, 0x0BFF)  # Tamil

# Light keyword nudges for short messages without enough script signals
SI_HINTS = ("කොහොමද", "ස්තු", "හෙලෝ", "හෙලෝයි", "මොකද්ද", "ආයුබෝවන්", "වන්න")
TA_HINTS = ("வணக்கம்", "நன்றி", "எப்படி", "என்ன", "ஹலோ", "வணக")

def _count_in_range(text: str, r: tuple[int, int]) -> int:
    lo, hi = r
    return sum(lo <= ord(c) <= hi for c in text)

def detect_language(text: str, hint: Optional[str]) -> Language:
    # 1) honor valid hint if present
    if hint in {"en", "si", "ta"}:
        return hint  # trusted by upstream

    # 2) primary signal by Unicode block counts
    si_count = _count_in_range(text, SI_RANGE)
    ta_count = _count_in_range(text, TA_RANGE)

    if si_count > ta_count and si_count > 0:
        return "si"
    if ta_count > si_count and ta_count > 0:
        return "ta"

    # 3) keyword nudges (for very short Latin-script queries)
    low = text.lower()
    if any(k in low for k in map(str.lower, SI_HINTS)):
        return "si"
    if any(k in low for k in map(str.lower, TA_HINTS)):
        return "ta"

    # 4) default fallback
    return "en"

from __future__ import annotations
import os, yaml
from typing import Dict

# Resolve repo root (…/CERT_Chatbot)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
CONTENT_DIR = os.path.join(ROOT, "content")
POLICY_DIR  = os.path.join(ROOT, "app", "policy")

def _read(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def load_slots() -> dict:
    with open(os.path.join(POLICY_DIR, "slots.yml"), "r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}

def load_quick_replies() -> dict:
    with open(os.path.join(CONTENT_DIR, "quick_replies.yml"), "r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}

def load_copybook(lang: str) -> Dict[str, str]:
    # file names in /content
    fname = {"en":"copybook.en.md","si":"copybook.si.md","ta":"copybook.ta.md"}[lang]
    raw = _read(os.path.join(CONTENT_DIR, fname))
    # parse simple "key: value" lines (skip headings/blank lines)
    lines = [ln.strip() for ln in raw.splitlines() if ln.strip() and not ln.startswith("#")]
    out: Dict[str, str] = {}
    for ln in lines:
        if ":" not in ln:
            continue
        k, v = ln.split(":", 1)
        out[k.strip()] = v.strip()
    return out

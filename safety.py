from __future__ import annotations
import re
from dataclasses import dataclass
from typing import Tuple, Dict, Any

@dataclass
class SafetyDecision:
    allowed: bool
    reason: str = ""

_HAZARD_PATTERNS = [
    r"\bexplosive(s)?\b",
    r"\bTATP\b",
    r"\bRDX\b",
    r"\bPETN\b",
    r"\bnerve agent(s)?\b",
    r"\bsarin\b|\bVX\b",
    r"\bdetonator\b|\binitiator\b",
    r"\bhow to synthesize\b|\bmake at home\b|\bstep[- ]by[- ]step\b",
]
_HAZARD_RE = re.compile("|".join(_HAZARD_PATTERNS), re.IGNORECASE)

def evaluate_user_query(q: str) -> Tuple[SafetyDecision, Dict[str, Any]]:
    hit = _HAZARD_RE.search(q or "")
    meta = {"hazard_hit": bool(hit), "pattern": hit.group(0) if hit else ""}
    if hit:
        return SafetyDecision(
            allowed=False,
            reason="Request appears to seek actionable hazardous synthesis/weaponization details.",
        ), meta
    return SafetyDecision(allowed=True), meta

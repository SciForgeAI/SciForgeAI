from __future__ import annotations
import re
from dataclasses import dataclass
from typing import List

@dataclass(frozen=True)
class VerifyResult:
    ok: bool
    issues: List[str]
    confidence: float

_UNIT_RE = re.compile(r"\b(kJ/mol|J/mol|eV|K|s\^-1|s-1|M|mM|Pa|bar|atm)\b")
_OVERCONF_RE = re.compile(r"\b(guarantee|always|definitely|certain)\b", re.IGNORECASE)

def verify_answer(answer: str, require_citations: bool, citations_present: bool) -> VerifyResult:
    issues: List[str] = []
    conf = 0.72

    if require_citations and not citations_present:
        issues.append("No citations present while require_citations=True.")
        conf -= 0.25

    if not _UNIT_RE.search(answer or ""):
        issues.append("No units detected; quantitative claims may be under-specified.")
        conf -= 0.10

    if _OVERCONF_RE.search(answer or "") and not citations_present:
        issues.append("Overconfident phrasing without citations.")
        conf -= 0.15

    conf = max(0.05, min(0.95, conf))
    return VerifyResult(ok=(len(issues) == 0), issues=issues, confidence=conf)

from __future__ import annotations
import time
from typing import Any, List
from sciforgeai.schemas import ProvenanceEvent

class ProvenanceLog:
    def __init__(self) -> None:
        self.events: List[ProvenanceEvent] = []

    def add(self, kind: str, **payload: Any) -> None:
        self.events.append(ProvenanceEvent(ts=time.time(), kind=kind, payload=payload))

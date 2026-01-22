from __future__ import annotations
from typing import Protocol, List, Dict, Any, Optional
import json

class LLM(Protocol):
    def complete(self, system: str, user: str, tools: Optional[List[Dict[str, Any]]] = None) -> str:
        ...

class StubPlannerLLM:
    """
    Deterministic stub that emits a plausible planning JSON.
    Replace with a real model provider (hosted or local) via an adapter.
    """
    def complete(self, system: str, user: str, tools: Optional[List[Dict[str, Any]]] = None) -> str:
        tool_names = [t.get("name","") for t in (tools or [])]
        return json.dumps(
            {
                "intent": "science_assistant",
                "plan": [
                    {"action": "rag_search", "args": {"k": 6}},
                    {"action": "tool_select", "args": {"available": tool_names}},
                    {"action": "draft", "args": {"citations": True}},
                    {"action": "verify", "args": {"checks": ["citations", "units", "overconfidence"]}},
                ],
                "tool_hints": tool_names[:8],
            },
            ensure_ascii=False,
        )

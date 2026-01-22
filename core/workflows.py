from __future__ import annotations
import uuid
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional

@dataclass
class Node:
    id: str
    name: str
    fn: Callable[[Dict[str, Any]], Dict[str, Any]]
    depends_on: List[str] = field(default_factory=list)

class WorkflowDAG:
    """
    Deterministic, in-process workflow orchestrator.
    Nodes can read dependency outputs via ctx["deps"].
    """
    def __init__(self) -> None:
        self.nodes: Dict[str, Node] = {}

    def add(self, name: str, fn: Callable[[Dict[str, Any]], Dict[str, Any]], depends_on: Optional[List[str]] = None) -> str:
        nid = str(uuid.uuid4())[:8]
        self.nodes[nid] = Node(id=nid, name=name, fn=fn, depends_on=list(depends_on or []))
        return nid

    def run(self, initial: Dict[str, Any]) -> Dict[str, Any]:
        done: Dict[str, Dict[str, Any]] = {}
        remaining = set(self.nodes.keys())

        while remaining:
            progressed = False
            for nid in list(remaining):
                node = self.nodes[nid]
                if all(d in done for d in node.depends_on):
                    ctx = dict(initial)
                    ctx["deps"] = {d: done[d] for d in node.depends_on}
                    done[nid] = node.fn(ctx)
                    remaining.remove(nid)
                    progressed = True
            if not progressed:
                cycle = [self.nodes[n].name for n in remaining]
                raise RuntimeError(f"Workflow has unmet deps/cycle: {cycle}")

        return {"results": done, "order": [self.nodes[n].name for n in done.keys()]}

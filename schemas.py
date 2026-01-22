from __future__ import annotations
from pydantic import BaseModel, Field
from typing import Any, Dict, List, Optional, Literal

class Citation(BaseModel):
    source_id: str
    title: str = ""
    url: str = ""
    snippet: str = ""
    score: float = 0.0

class ProvenanceEvent(BaseModel):
    ts: float
    kind: str
    payload: Dict[str, Any] = Field(default_factory=dict)

class ToolCall(BaseModel):
    tool: str
    args: Dict[str, Any] = Field(default_factory=dict)

class AgentStep(BaseModel):
    kind: Literal["thought", "tool_call", "tool_result", "note", "warning"]
    content: str = ""
    tool_call: Optional[ToolCall] = None
    tool_result: Optional[Dict[str, Any]] = None

class QueryRequest(BaseModel):
    query: str
    files: List[str] = Field(default_factory=list)
    mode: Literal["chat", "workflow"] = "chat"
    max_steps: int = 12
    require_citations: bool = True

class QueryResponse(BaseModel):
    answer: str
    steps: List[AgentStep] = Field(default_factory=list)
    citations: List[Citation] = Field(default_factory=list)
    provenance: List[ProvenanceEvent] = Field(default_factory=list)
    confidence: float = 0.5
    safety: Dict[str, Any] = Field(default_factory=dict)

from __future__ import annotations
from fastapi import FastAPI
from sciforgeai.config import settings
from sciforgeai.core.logging import configure_logging
from sciforgeai.schemas import QueryRequest, QueryResponse, AgentStep, Citation, ProvenanceEvent
from sciforgeai.storage.db import SqliteStore
from sciforgeai.storage.vectordb import Embedder, InMemoryVectorIndex
from sciforgeai.core.rag import RAG
from sciforgeai.core.agent import SciForgeAIAgent
from sciforgeai.tools.python_sandbox import PythonSandboxTool
from sciforgeai.tools.rdkit_props import RDKitPropsTool
from sciforgeai.tools.fit_arrhenius import ArrheniusFitTool
from sciforgeai.tools.qc_workflow_plan import QCWorkflowPlanTool

configure_logging()

store = SqliteStore(settings.db_path)
embedder = Embedder(settings.embedder_model)
index = InMemoryVectorIndex(embedder)
rag = RAG(store, index)

# Seed a small internal corpus (replace with your ingestion pipeline)
rag.ingest_document(
    doc_id="sciforgeai_overview",
    title="SciForgeAI Overview",
    url="",
    content=(
        "SciForgeAI is a scientific copilot with retrieval, tool execution, provenance, and verification. "
        "It supports chemistry and physical science workflows."
    ),
)

tools = [
    PythonSandboxTool(),
    RDKitPropsTool(),
    ArrheniusFitTool(),
    QCWorkflowPlanTool(),
]
agent = SciForgeAIAgent(rag=rag, tools=tools)

app = FastAPI(title="SciForgeAI API", version="0.1.0")

@app.get("/health")
def health() -> dict:
    return {"ok": True, "name": "SciForgeAI"}

@app.post("/query", response_model=QueryResponse)
def query(req: QueryRequest) -> QueryResponse:
    result = agent.run(req.query, require_citations=req.require_citations, max_steps=req.max_steps)
    return QueryResponse(
        answer=result["answer"],
        steps=[AgentStep(**s) for s in result["steps"]],
        citations=[Citation(**c) for c in result["citations"]],
        provenance=[ProvenanceEvent(**p) for p in result["provenance"]],
        confidence=float(result["confidence"]),
        safety=dict(result["safety"]),
    )

from __future__ import annotations
import json
import typer
from rich import print
from rich.console import Console
from rich.panel import Panel

from sciforgeai.config import settings
from sciforgeai.storage.db import SqliteStore
from sciforgeai.storage.vectordb import Embedder, InMemoryVectorIndex
from sciforgeai.core.rag import RAG
from sciforgeai.core.agent import SciForgeAIAgent
from sciforgeai.tools.python_sandbox import PythonSandboxTool
from sciforgeai.tools.rdkit_props import RDKitPropsTool
from sciforgeai.tools.fit_arrhenius import ArrheniusFitTool
from sciforgeai.tools.qc_workflow_plan import QCWorkflowPlanTool

app = typer.Typer(add_completion=False)
console = Console()

def build_agent() -> SciForgeAIAgent:
    store = SqliteStore(settings.db_path)
    embedder = Embedder(settings.embedder_model)
    index = InMemoryVectorIndex(embedder)
    rag = RAG(store, index)
    rag.ingest_document(
        doc_id="sciforgeai_overview",
        title="SciForgeAI Overview",
        url="",
        content="SciForgeAI is a scientific copilot with retrieval, tools, provenance, and verification.",
    )
    tools = [PythonSandboxTool(), RDKitPropsTool(), ArrheniusFitTool(), QCWorkflowPlanTool()]
    return SciForgeAIAgent(rag=rag, tools=tools)

@app.command()
def query(text: str, no_cite: bool = False) -> None:
    agent = build_agent()
    res = agent.run(text, require_citations=not no_cite, max_steps=settings.max_steps)
    console.print(Panel(res["answer"], title="SciForgeAI"))
    console.print({"confidence": res["confidence"], "safety": res["safety"]})

@app.callback(invoke_without_command=True)
def main(ctx: typer.Context, text: str = typer.Argument(None)) -> None:
    if text is None:
        print("Usage: sciforgeai \"your query\"  (or sciforgeai query \"...\" )")
        raise typer.Exit(code=0)
    query(text)


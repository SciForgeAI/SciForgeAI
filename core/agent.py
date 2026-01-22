from __future__ import annotations
import json
import uuid
from typing import Any, Dict, List, Optional

from sciforgeai.schemas import AgentStep
from sciforgeai.safety import evaluate_user_query
from sciforgeai.core.llm import LLM, StubPlannerLLM
from sciforgeai.core.provenance import ProvenanceLog
from sciforgeai.core.verify import verify_answer
from sciforgeai.core.rag import RAG
from sciforgeai.tools.base import Tool

class SciForgeAIAgent:
    """
    Complex-but-readable agent loop with:
      - Safety gate
      - Retrieval (citations)
      - Planning (stub by default)
      - Tool selection + execution
      - Drafting with explicit assumptions
      - Verification -> confidence
      - Provenance log
    """
    def __init__(self, rag: RAG, tools: List[Tool], llm: Optional[LLM] = None) -> None:
        self.rag = rag
        self.tools = {t.name: t for t in tools}
        self.llm = llm or StubPlannerLLM()

    def _tool_specs(self) -> List[Dict[str, Any]]:
        return [{"name": t.name, "description": t.description} for t in self.tools.values()]

    def run(self, query: str, require_citations: bool = True, max_steps: int = 12) -> Dict[str, Any]:
        run_id = str(uuid.uuid4())
        prov = ProvenanceLog()
        steps: List[AgentStep] = []

        decision, safety_meta = evaluate_user_query(query)
        prov.add("safety_checked", allowed=decision.allowed, meta=safety_meta)

        if not decision.allowed:
            steps.append(AgentStep(kind="warning", content=decision.reason))
            answer = (
                "I can’t help with actionable hazardous instructions. "
                "If you share your goal at a high level, I can help with safer scientific context and citations."
            )
            return {
                "run_id": run_id,
                "answer": answer,
                "steps": [s.model_dump() for s in steps],
                "citations": [],
                "provenance": [e.model_dump() for e in prov.events],
                "confidence": 0.2,
                "safety": {"allowed": False, "reason": decision.reason, **safety_meta},
            }

        # Retrieval
        citations = self.rag.search(query, k=6) if require_citations else []
        prov.add("rag_search", k=6, hits=len(citations))
        if citations:
            steps.append(AgentStep(kind="note", content=f"Retrieved {len(citations)} context chunks."))

        # Planning (stub)
        plan_raw = self.llm.complete(
            system="You are SciForgeAI. Output a JSON plan. Prefer verification and citations.",
            user=query,
            tools=self._tool_specs(),
        )
        prov.add("planner_output", raw=plan_raw[:2000])
        steps.append(AgentStep(kind="thought", content="Planner produced a JSON plan."))

        # Tool selection (heuristic baseline; replace with model tool-calling)
        tool_results: Dict[str, Any] = {}
        qlow = (query or "").lower()

        # RDKit descriptors if SMILES present
        if "smiles" in qlow and "rdkit_props" in self.tools:
            smi = ""
            if ":" in query:
                smi = query.split(":", 1)[-1].strip()
            if smi:
                steps.append(AgentStep(kind="tool_call", content="", tool_call={"tool": "rdkit_props", "args": {"smiles": smi}}))
                res = self.tools["rdkit_props"].run(smiles=smi)
                tool_results["rdkit_props"] = res
                steps.append(AgentStep(kind="tool_result", content="RDKit properties computed.", tool_result=res))
                prov.add("tool_ran", tool="rdkit_props", ok=bool(res.get("ok", False)))

        # Arrhenius fit if payload present
        if "arrhenius" in qlow and "fit_arrhenius" in self.tools and "{" in query and "}" in query:
            try:
                blob = query[query.index("{"):query.rindex("}")+1]
                obj = json.loads(blob)
                steps.append(AgentStep(kind="tool_call", content="", tool_call={"tool": "fit_arrhenius", "args": obj}))
                res = self.tools["fit_arrhenius"].run(**obj)
                tool_results["fit_arrhenius"] = res
                steps.append(AgentStep(kind="tool_result", content="Arrhenius fit computed.", tool_result=res))
                prov.add("tool_ran", tool="fit_arrhenius", ok=bool(res.get("ok", False)))
            except Exception as e:
                steps.append(AgentStep(kind="note", content="Arrhenius tool is available; supply JSON like {"T_kelvin":[...],"k":[...]}."))

        # QC workflow plan stub
        if any(tok in qlow for tok in ["qc", "dft", "orca", "pyscf"]) and "qc_workflow_plan" in self.tools:
            steps.append(AgentStep(kind="tool_call", content="", tool_call={"tool": "qc_workflow_plan", "args": {"system": query}}))
            res = self.tools["qc_workflow_plan"].run(system=query)
            tool_results["qc_workflow_plan"] = res
            steps.append(AgentStep(kind="tool_result", content="QC workflow plan prepared.", tool_result=res))
            prov.add("tool_ran", tool="qc_workflow_plan", ok=bool(res.get("ok", False)))

        # Draft response (explicit, cite-ready)
        cite_lines: List[str] = []
        for i, c in enumerate(citations[:5], start=1):
            ref = c.url if c.url else c.source_id
            cite_lines.append(f"[{i}] {c.title or 'Source'} — {ref}")

        answer_lines: List[str] = []
        answer_lines.append("SciForgeAI response:")
        answer_lines.append("")
        answer_lines.append("Summary:")
        answer_lines.append("- I can help with property estimation, workflow planning, fitting, and literature-grounded explanations.")
        if tool_results:
            answer_lines.append("")
            answer_lines.append("Computed / prepared:")
            for name, res in tool_results.items():
                compact = json.dumps(res, ensure_ascii=False)[:900]
                answer_lines.append(f"- {name}: {compact}")
        else:
            answer_lines.append("")
            answer_lines.append("No tools were executed for this query (either not triggered or optional deps not installed).")

        if citations:
            answer_lines.append("")
            answer_lines.append("Citations:")
            answer_lines.extend(cite_lines)

        answer = "\n".join(answer_lines).strip()
        prov.add("draft_answer", chars=len(answer))

        vr = verify_answer(answer, require_citations=require_citations, citations_present=bool(citations))
        if vr.issues:
            steps.append(AgentStep(kind="warning", content="Verification issues: " + "; ".join(vr.issues)))
        prov.add("verified", ok=vr.ok, confidence=vr.confidence, issues=vr.issues)

        return {
            "run_id": run_id,
            "answer": answer,
            "steps": [s.model_dump() for s in steps],
            "citations": [c.model_dump() for c in citations],
            "provenance": [e.model_dump() for e in prov.events],
            "confidence": float(vr.confidence),
            "safety": {"allowed": True, **safety_meta},
        }

# SciForgeAI Architecture

SciForgeAI is structured as a **capability system**:
- Retrieval provides *context + citations*
- Tools provide *bounded actions*
- Workflows provide *reproducible orchestration*
- Verification provides *safety + epistemic checks*
- Provenance provides *auditability*

## Data flow
1. User query -> Safety gate
2. Retrieval -> citation candidates
3. Planner -> step proposal (model-driven or heuristic)
4. Tool execution -> results with metadata
5. Draft -> answer + citations
6. Verify -> confidence + issues
7. Persist -> run + provenance

## Modules
- `storage/`: SQLite store + vector index abstraction
- `core/rag.py`: ingestion + search
- `core/agent.py`: structured agent loop
- `tools/`: chemistry + fitting + sandbox adapters
- `core/workflows.py`: DAG scheduler with deterministic execution
- `core/verify.py`: lightweight verifiers (expand per domain)

## Roadmap pointers
- Add PDF ingestion with strict provenance (file hash, extraction method, offsets)
- Add domain validators (charge/mass balance, spin sanity, phase rules)
- Add structured scientific notebook export (Jupyter + SI bundle)

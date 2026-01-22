# SciForgeAI

SciForgeAI is an open-source **Scientific Copilot + Workflow Runner** for chemistry and physical science.
It combines retrieval (citations), tool execution, provenance, verification, and reproducible workflows.

> **Status:** early but fully runnable skeleton. Most heavy capabilities are behind *optional* extras.

## What it does (today)
- **FastAPI service** (`/query`) + **CLI** to run a science copilot locally
- **RAG + citations** over an internal document store (SQLite) with a pluggable vector index
- **Tool-using agent** with structured steps and safety gate
- **Workflow DAG engine** for reproducible compute chains
- **Provenance logging** (JSONL) for every run
- Optional chemistry tools (RDKit descriptors), kinetics fitting, QC workflow planning stub

## What it is designed for (next)
- PDF ingestion (papers, SI, lab notes) -> chunking -> indexed search
- Plug-in tool adapters for RDKit, PySCF/ORCA, MD engines, fitting, plotting
- Strong verifiers: units/dimensional analysis, constraints, uncertainty propagation
- Dataset/version registry and benchmark harnesses

---

## Quickstart (local)

### 1) Create a venv and install
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -U pip
pip install -e ".[dev]"
```

### 2) Run the API
```bash
uvicorn sciforgeai.app:app --reload
```

### 3) Query
```bash
curl -s http://127.0.0.1:8000/query \
  -H "Content-Type: application/json" \
  -d '{"query":"Create a QC workflow for acetone, DFT PBE0", "require_citations": true}'
```

### 4) Run the CLI
```bash
sciforgeai "SMILES: CCO"
```

---

## Repository layout
- `sciforgeai/` — core library + agent + tools + storage + API
- `docs/` — architecture + governance docs
- `examples/` — minimal demos and sample inputs
- `tests/` — sanity tests for CI

---

## License
Apache-2.0 (see `LICENSE`).

## Security
Please see `SECURITY.md`.

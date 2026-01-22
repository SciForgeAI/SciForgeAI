# Contributing to SciForgeAI

## Principles
- Prefer reproducibility: every result should be replayable.
- Prefer provenance: record what was run, with inputs, versions, and assumptions.
- Prefer verification: units, constraints, and citations are first-class.

## Development setup
```bash
python -m venv .venv
source .venv/bin/activate
pip install -U pip
pip install -e ".[dev]"
pre-commit install
```

## Pull requests
- Add/adjust tests for behavior changes.
- Keep new tools behind a stable `Tool` interface.
- Document new capabilities in `docs/ARCHITECTURE.md`.

## Code style
- Ruff for linting, MyPy for type checks.
- Keep functions small and deterministic where possible.

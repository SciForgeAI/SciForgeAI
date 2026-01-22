# Usage

## API
Start:
```bash
uvicorn sciforgeai.app:app --reload
```

Query:
```bash
curl -s http://127.0.0.1:8000/query \
  -H "Content-Type: application/json" \
  -d '{"query":"SMILES: CCO", "require_citations": false}'
```

## CLI
```bash
sciforgeai "SMILES: CCO"
sciforgeai "Fit Arrhenius { \"T_kelvin\":[298,308,318], \"k\":[1.2,2.0,3.3] }"
```

## Optional extras
- `pip install -e ".[ml]"` for sentence-transformers embeddings
- `pip install -e ".[chem]"` for RDKit descriptors (platform permitting)

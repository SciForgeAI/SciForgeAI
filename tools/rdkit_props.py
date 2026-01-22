from __future__ import annotations
from typing import Any, Dict
from sciforgeai.tools.base import Tool

class RDKitPropsTool(Tool):
    name = "rdkit_props"
    description = "Compute basic molecular descriptors from SMILES (optional dependency: RDKit)."

    def run(self, smiles: str) -> Dict[str, Any]:
        try:
            from rdkit import Chem  # type: ignore
            from rdkit.Chem import Descriptors  # type: ignore
        except Exception:
            return {"ok": False, "error": "RDKit not installed. Install extras: pip install -e '.[chem]'."}

        m = Chem.MolFromSmiles(smiles)
        if m is None:
            return {"ok": False, "error": "Invalid SMILES."}

        return {
            "ok": True,
            "smiles": smiles,
            "MW": float(Descriptors.MolWt(m)),
            "LogP": float(Descriptors.MolLogP(m)),
            "HBD": int(Descriptors.NumHDonors(m)),
            "HBA": int(Descriptors.NumHAcceptors(m)),
            "TPSA": float(Descriptors.TPSA(m)),
            "RotB": int(Descriptors.NumRotatableBonds(m)),
        }

from __future__ import annotations
from typing import Any, Dict, List
import numpy as np
from sciforgeai.tools.base import Tool

class ArrheniusFitTool(Tool):
    name = "fit_arrhenius"
    description = "Fit Arrhenius parameters from (T, k) data; returns A and Ea with uncertainty."

    def run(self, T_kelvin: List[float], k: List[float]) -> Dict[str, Any]:
        if len(T_kelvin) != len(k) or len(k) < 3:
            return {"ok": False, "error": "Need >=3 paired points."}

        T = np.array(T_kelvin, dtype=float)
        kval = np.array(k, dtype=float)
        if np.any(T <= 0) or np.any(kval <= 0):
            return {"ok": False, "error": "T and k must be positive."}

        # ln k = ln A - Ea/(R*T)
        R = 8.31446261815324
        x = 1.0 / T
        y = np.log(kval)
        X = np.vstack([np.ones_like(x), -x / R]).T
        beta, *_ = np.linalg.lstsq(X, y, rcond=None)
        lnA = float(beta[0])
        Ea = float(beta[1])  # J/mol

        # uncertainties
        yhat = X @ beta
        rss = float(((y - yhat) ** 2).sum())
        n, p = X.shape
        dof = max(n - p, 1)
        sigma2 = rss / dof
        cov = sigma2 * np.linalg.inv(X.T @ X)
        se_lnA = float(np.sqrt(cov[0, 0]))
        se_Ea = float(np.sqrt(cov[1, 1]))

        return {
            "ok": True,
            "lnA": lnA,
            "A": float(np.exp(lnA)),
            "Ea_J_per_mol": Ea,
            "Ea_kJ_per_mol": Ea / 1000.0,
            "stderr_lnA": se_lnA,
            "stderr_Ea_J_per_mol": se_Ea,
            "rss": rss,
            "dof": dof,
        }

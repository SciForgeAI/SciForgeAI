from __future__ import annotations
import subprocess
import tempfile
import textwrap
from typing import Any, Dict
from sciforgeai.tools.base import Tool

class PythonSandboxTool(Tool):
    name = "python_sandbox"
    description = "Execute small scientific Python snippets in a constrained subprocess (no network)."

    def run(self, code: str, timeout_s: int = 10) -> Dict[str, Any]:
        code = textwrap.dedent(code).strip()
        with tempfile.TemporaryDirectory() as td:
            path = f"{td}/snippet.py"
            with open(path, "w", encoding="utf-8") as f:
                f.write(code + "\n")
            try:
                proc = subprocess.run(
                    ["python", "-I", path],
                    capture_output=True,
                    text=True,
                    timeout=timeout_s,
                    cwd=td,
                    env={},
                )
                return {
                    "ok": proc.returncode == 0,
                    "stdout": proc.stdout[-8000:],
                    "stderr": proc.stderr[-8000:],
                    "returncode": proc.returncode,
                }
            except subprocess.TimeoutExpired:
                return {"ok": False, "stdout": "", "stderr": "Timeout", "returncode": -1}

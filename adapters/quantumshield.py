from __future__ import annotations

import os
import subprocess
import sys
import time
from pathlib import Path

from adapters import AdapterResult


class QuantumShieldAdapter:
    name = "quantumshield"
    pinned_version = "0.8.0"

    def __init__(self, python_path: str | None = None) -> None:
        self.python_path = python_path or os.environ.get("PYTHON_BIN", sys.executable)

    def run(self, target_dir: Path, out_path: Path, language: str) -> AdapterResult:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        env = os.environ.copy()
        extra_path = os.environ.get("QUANTUMSHIELD_PATH")
        if extra_path:
            env["PYTHONPATH"] = f"{extra_path}{os.pathsep}{env.get('PYTHONPATH', '')}".rstrip(os.pathsep)

        t0 = time.monotonic()
        proc = subprocess.run(
            [
                self.python_path,
                "-m",
                "quantumshield",
                "scan",
                str(target_dir),
                "--cbom",
                str(out_path),
                "--fail-on",
                "none",
            ],
            text=True,
            capture_output=True,
            env=env,
        )
        return AdapterResult(
            tool=self.name,
            version=self.pinned_version,
            cbom_path=out_path,
            duration_sec=round(time.monotonic() - t0, 3),
            exit_code=proc.returncode,
            stderr=proc.stderr.strip(),
        )

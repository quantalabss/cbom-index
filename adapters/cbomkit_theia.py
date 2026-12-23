from __future__ import annotations

import os
import subprocess
import time
from pathlib import Path

from adapters import AdapterResult

DEFAULT_THEIA_BIN = "/tmp/cbomkit-theia"


class CbomkitTheiaAdapter:
    name = "cbomkit-theia"
    pinned_version = "1.3.0"

    def __init__(self, bin_path: str | None = None) -> None:
        self.bin_path = bin_path or os.environ.get("CBOMKIT_THEIA_BIN", DEFAULT_THEIA_BIN)

    def run(self, target_dir: Path, out_path: Path, language: str) -> AdapterResult:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        t0 = time.monotonic()
        proc = subprocess.run(
            [self.bin_path, "dir", str(target_dir), "--spec-version", "1.6"],
            text=True,
            capture_output=True,
        )
        duration = round(time.monotonic() - t0, 3)
        if proc.returncode == 0 and proc.stdout.strip().startswith("{"):
            out_path.write_text(proc.stdout, encoding="utf-8")
        return AdapterResult(
            tool=self.name,
            version=self.pinned_version,
            cbom_path=out_path,
            duration_sec=duration,
            exit_code=proc.returncode,
            stderr=proc.stderr.strip(),
        )

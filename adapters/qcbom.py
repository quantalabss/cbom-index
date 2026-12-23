from __future__ import annotations

import os
import subprocess
import time
from pathlib import Path

from adapters import AdapterResult

DEFAULT_QCBOM_BIN = "/home/azureuser/dev/qcbom/target/release/qcbom"


class QcbomAdapter:
    name = "qcbom"
    pinned_version = "0.2.0"

    def __init__(self, bin_path: str | None = None) -> None:
        self.bin_path = bin_path or os.environ.get("QCBOM_BIN", DEFAULT_QCBOM_BIN)

    def run(self, target_dir: Path, out_path: Path, language: str) -> AdapterResult:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        t0 = time.monotonic()
        proc = subprocess.run(
            [self.bin_path, "scan", "--format", "cdx16", "-o", str(out_path), str(target_dir)],
            text=True,
            capture_output=True,
        )
        return AdapterResult(
            tool=self.name,
            version=self.pinned_version,
            cbom_path=out_path,
            duration_sec=round(time.monotonic() - t0, 3),
            exit_code=proc.returncode,
            stderr=proc.stderr.strip(),
        )

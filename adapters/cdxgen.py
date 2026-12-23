from __future__ import annotations

import os
import subprocess
import time
from pathlib import Path

from adapters import AdapterResult

DEFAULT_CDXGEN_BIN = "/home/azureuser/dev/quantacipher-platform/node_modules/.bin/cdxgen"


class CdxgenAdapter:
    name = "cdxgen"
    pinned_version = "10.11.0"

    def __init__(self, bin_path: str | None = None) -> None:
        self.bin_path = bin_path or os.environ.get("CDXGEN_BIN", DEFAULT_CDXGEN_BIN)

    def run(self, target_dir: Path, out_path: Path, language: str) -> AdapterResult:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        cdx_home = out_path.parent / "cdxgen-home"
        cdx_tmp = out_path.parent / "cdxgen-tmp"
        cdx_home.mkdir(parents=True, exist_ok=True)
        cdx_tmp.mkdir(parents=True, exist_ok=True)
        env = dict(os.environ)
        env["HOME"] = str(cdx_home)
        env["XDG_DATA_HOME"] = str(cdx_home / ".local" / "share")
        env["TMPDIR"] = str(cdx_tmp)
        t0 = time.monotonic()
        proc = subprocess.run(
            [
                self.bin_path,
                "--include-crypto",
                "--spec-version",
                "1.6",
                "-t",
                language,
                "-o",
                str(out_path),
                str(target_dir),
            ],
            env=env,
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

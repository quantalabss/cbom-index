from __future__ import annotations

import hashlib
from pathlib import Path

from adapters import ToolAdapter
from scorer.normalize import canonical_for_determinism


def check_determinism(adapter: ToolAdapter, target_dir: Path, work_dir: Path, language: str) -> dict:
    run1 = adapter.run(target_dir, work_dir / f"{adapter.name}_{language}_run1.json", language)
    run2 = adapter.run(target_dir, work_dir / f"{adapter.name}_{language}_run2.json", language)

    if run1.exit_code != 0 or run2.exit_code != 0 or not run1.cbom_path.exists() or not run2.cbom_path.exists():
        return {
            "deterministic": False,
            "run1_exit": run1.exit_code,
            "run2_exit": run2.exit_code,
            "error": run1.stderr or run2.stderr or "CBOM output file was not created",
        }

    h1 = hashlib.sha256(canonical_for_determinism(run1.cbom_path).encode("utf-8")).hexdigest()
    h2 = hashlib.sha256(canonical_for_determinism(run2.cbom_path).encode("utf-8")).hexdigest()
    return {
        "deterministic": h1 == h2,
        "sha256_run1": h1,
        "sha256_run2": h2,
        "duration_sec_run1": run1.duration_sec,
        "duration_sec_run2": run2.duration_sec,
        "cbom_path": str(run1.cbom_path),
    }

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Protocol


@dataclass
class AdapterResult:
    tool: str
    version: str
    cbom_path: Path
    duration_sec: float
    exit_code: int
    stderr: str = ""


class ToolAdapter(Protocol):
    name: str
    pinned_version: str

    def run(self, target_dir: Path, out_path: Path, language: str) -> AdapterResult:
        ...

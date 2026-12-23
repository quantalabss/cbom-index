from __future__ import annotations

from collections import defaultdict
from dataclasses import asdict
from typing import Any

from scorer.normalize import NormalizedFinding, norm_algo


def _file_matches(finding_file: str | None, plant_file: str) -> bool:
    if not finding_file:
        return False
    f_norm = finding_file.replace("\\", "/").lstrip("./")
    p_norm = plant_file.replace("\\", "/").lstrip("./")
    return f_norm == p_norm or f_norm.endswith("/" + p_norm) or p_norm.endswith("/" + f_norm)


def _algo_matches(finding: NormalizedFinding, plant: dict[str, Any]) -> bool:
    p_algo = norm_algo(plant["algorithm"])
    if finding.algorithm == p_algo or norm_algo(finding.raw_name) == p_algo:
        return True
    # Dependency name prefix/contains check (e.g. pkg:pypi/cryptography@42.0.5)
    if plant["asset_type"] == "dependency":
        return p_algo in finding.algorithm or p_algo in finding.raw_name.lower()
    return False


def score_findings(
    plants: list[dict[str, Any]],
    findings: list[NormalizedFinding],
    line_tolerance: int = 3,
) -> dict[str, Any]:
    real_plants = [p for p in plants if not p.get("is_trap")]
    traps = [p for p in plants if p.get("is_trap")]

    matched_plant_ids: set[str] = set()
    used_finding_indices: set[int] = set()
    trap_hits: list[dict[str, Any]] = []
    review_queue: list[dict[str, Any]] = []

    # 1. Match true positives
    for p in real_plants:
        p_line = p["line"]
        for idx, f in enumerate(findings):
            if idx in used_finding_indices:
                continue
            if not _algo_matches(f, p):
                continue
            if f.file and not _file_matches(f.file, p["file"]):
                continue
            if f.file and f.line is not None and p["asset_type"] not in {"dependency", "certificate"}:
                if abs(f.line - p_line) > line_tolerance:
                    continue
            # If tool emits no file path at all, allow match only for dependencies
            if not f.file and p["asset_type"] != "dependency":
                continue

            matched_plant_ids.add(p["id"])
            used_finding_indices.add(idx)
            break

    # 2. Check traps (false positives)
    for t in traps:
        for idx, f in enumerate(findings):
            if idx in used_finding_indices:
                continue
            if not _algo_matches(f, t):
                continue
            if f.file and _file_matches(f.file, t["file"]):
                if f.line is None or abs(f.line - t["line"]) <= line_tolerance:
                    trap_hits.append({"trap_id": t["id"], "file": t["file"], "line": t["line"], "finding": asdict(f)})
                    used_finding_indices.add(idx)
                    break

    # 3. Unmatched findings -> review queue (not blindly marked FP)
    for idx, f in enumerate(findings):
        if idx not in used_finding_indices:
            review_queue.append(asdict(f))

    tp = len(matched_plant_ids)
    fn = len(real_plants) - tp
    trap_fp = len(trap_hits)

    recall = round(tp / len(real_plants), 4) if real_plants else 0.0
    trap_precision = round(tp / (tp + trap_fp), 4) if (tp + trap_fp) else 0.0
    conservative_precision = round(tp / (tp + trap_fp + len(review_queue)), 4) if (tp + trap_fp + len(review_queue)) else 0.0

    def breakdown(field: str) -> dict[str, dict[str, Any]]:
        groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for p in real_plants:
            groups[str(p[field])].append(p)
        out: dict[str, dict[str, Any]] = {}
        for k, items in sorted(groups.items()):
            hits = sum(1 for p in items if p["id"] in matched_plant_ids)
            out[k] = {
                "total": len(items),
                "matched": hits,
                "recall": round(hits / len(items), 4) if items else 0.0,
            }
        return out

    return {
        "total_plants": len(real_plants),
        "total_traps": len(traps),
        "true_positives": tp,
        "false_negatives": fn,
        "trap_false_positives": trap_fp,
        "unmatched_for_review": len(review_queue),
        "recall": recall,
        "precision_vs_traps": trap_precision,
        "precision_conservative": conservative_precision,
        "by_level": breakdown("level"),
        "by_asset_type": breakdown("asset_type"),
        "missed_ids": [p["id"] for p in real_plants if p["id"] not in matched_plant_ids],
        "trap_hits": trap_hits,
        "review_queue": review_queue,
    }

#!/usr/bin/env python3
"""Export tools.json + results/public_results.json into docs/data/leaderboard.json and README.md."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _sum_level(by_level: dict, keys: list[str]) -> str:
    tot = 0
    hit = 0
    for k in keys:
        if k in by_level:
            tot += by_level[k]["total"]
            hit += by_level[k]["matched"]
    return f"{hit}/{tot}" if tot else "0/0"


def main() -> None:
    tools_reg = json.loads((ROOT / "tools.json").read_text(encoding="utf-8"))
    pub_res = json.loads((ROOT / "results" / "public_results.json").read_text(encoding="utf-8"))

    rows = []
    for t in tools_reg.get("tools", []):
        tid = t["id"]
        tdata = pub_res.get("tools", {}).get(tid, {})
        langs = tdata.get("languages", {})
        for lang, ldata in langs.items():
            sc = ldata.get("score", {})
            det = ldata.get("determinism", {})
            if "error" in sc:
                continue
            rows.append({
                "tool_id": tid,
                "tool_name": t["name"],
                "maintainer": t["maintainer"],
                "license": t["license"],
                "version": tdata.get("version", t["pinned_version"]),
                "language": lang,
                "plants": sc["total_plants"],
                "tp": sc["true_positives"],
                "recall": sc["recall"],
                "precision_vs_traps": sc["precision_vs_traps"],
                "precision_conservative": sc["precision_conservative"],
                "unmatched_review": sc["unmatched_for_review"],
                "deterministic": bool(det.get("deterministic")),
                "by_level": sc.get("by_level", {}),
                "by_asset_type": sc.get("by_asset_type", {}),
            })

    out = {
        "benchmark_version": tools_reg.get("benchmark_version", "0.1.0"),
        "suite": "public",
        "tools": tools_reg.get("tools", []),
        "leaderboard": rows,
    }
    out_path = ROOT / "docs" / "data" / "leaderboard.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")

    # Sync README.md leaderboard table
    readme_path = ROOT / "README.md"
    if readme_path.exists():
        md_lines = [
            "| Tool | Version | Language | Plants | TP | Recall | Precision (vs Traps) | L1 Direct | L2–L4 | L5 Deps/Certs | Review Queue | Deterministic |",
            "| :--- | :--- | :--- | ---: | ---: | ---: | ---: | :---: | :---: | :---: | ---: | :---: |",
        ]
        for r in rows:
            l1 = _sum_level(r["by_level"], ["L1_direct"])
            l24 = _sum_level(r["by_level"], ["L2_alias", "L3_wrapper", "L4_config"])
            l5 = _sum_level(r["by_level"], ["L5_dep_artifact"])
            det_str = "Yes" if r["deterministic"] else "No"
            md_lines.append(
                f"| **{r['tool_name']}** | `{r['version']}` | `{r['language']}` | {r['plants']} | {r['tp']} | "
                f"**{r['recall']*100:.1f}%** | {r['precision_vs_traps']*100:.1f}% | {l1} | {l24} | {l5} | "
                f"{r['unmatched_review']} | {det_str} |"
            )
        block = "<!-- LEADERBOARD:START -->\n" + "\n".join(md_lines) + "\n<!-- LEADERBOARD:END -->"
        readme_text = readme_path.read_text(encoding="utf-8")
        updated = re.sub(
            r"<!-- LEADERBOARD:START -->.*?<!-- LEADERBOARD:END -->",
            block,
            readme_text,
            flags=re.DOTALL,
        )
        readme_path.write_text(updated, encoding="utf-8")

    print(f"Exported {len(rows)} leaderboard rows to {out_path}")


if __name__ == "__main__":
    main()

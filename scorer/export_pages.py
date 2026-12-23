#!/usr/bin/env python3
"""Export tools.json + results/public_results.json into docs/data/leaderboard.json."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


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
    print(f"Exported {len(rows)} leaderboard rows to {out_path}")


if __name__ == "__main__":
    main()

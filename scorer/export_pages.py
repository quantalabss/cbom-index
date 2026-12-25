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


def _extract_rows(tools_reg: dict, res_data: dict) -> list[dict]:
    rows = []
    for t in tools_reg.get("tools", []):
        tid = t["id"]
        tdata = res_data.get("tools", {}).get(tid, {})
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
    return rows


def main() -> None:
    tools_reg = json.loads((ROOT / "tools.json").read_text(encoding="utf-8"))
    pub_res = json.loads((ROOT / "results" / "public_results.json").read_text(encoding="utf-8"))
    blind_path = ROOT / "results" / "blind_results.json"
    hidden_path = blind_path if blind_path.exists() else (ROOT / "results" / "hidden_results.json")
    hidden_res = json.loads(hidden_path.read_text(encoding="utf-8")) if hidden_path.exists() else {"tools": {}}
    rw_path = ROOT / "results" / "realworld_results.json"
    rw_res = json.loads(rw_path.read_text(encoding="utf-8")) if rw_path.exists() else {"targets": [], "tools": {}}

    rows = _extract_rows(tools_reg, pub_res)
    hidden_rows = _extract_rows(tools_reg, hidden_res)

    # Compute transparent Overall Index Score (0-100) from Blind Suite + Real-World Surfaces
    overall_index = []
    for t in tools_reg.get("tools", []):
        tid = t["id"]
        t_hidden = [r for r in hidden_rows if r["tool_id"] == tid]
        if not t_hidden:
            continue
        plants = sum(r["plants"] for r in t_hidden)
        tp = sum(r["tp"] for r in t_hidden)
        fp_traps = sum(
            round(r["tp"] / r["precision_vs_traps"] - r["tp"])
            for r in t_hidden
            if r["precision_vs_traps"] < 1 and r["tp"] > 0
        )
        recall = (tp / plants) if plants else 0.0
        trap_prec = (tp / (tp + fp_traps)) if (tp + fp_traps) else 0.0
        if tp == 0 and fp_traps == 0:
            trap_prec = 0.0
        det_ok = all(r["deterministic"] for r in t_hidden)

        # 7 measured surface checks
        rw = rw_res.get("tools", {}).get(tid, {})
        has_source = any(
            sum(r["by_level"].get(k, {}).get("matched", 0) for k in ("L1_direct", "L2_alias", "L3_wrapper")) > 0
            for r in t_hidden
        )
        has_config = any(r["by_level"].get("L4_config", {}).get("matched", 0) > 0 for r in t_hidden)
        has_deps = (rw.get("NodeGoat", {}).get("packages", 0) > 0) or (rw.get("open5gs", {}).get("packages", 0) > 0)
        has_certs = any(r["by_level"].get("L5_dep_artifact", {}).get("matched", 0) > 0 for r in t_hidden)
        bk_surf = rw.get("binary-keystore-pack", {}).get("surfaces", {})
        has_elf = bool(bk_surf.get("elf"))
        has_der = bool(bk_surf.get("der"))
        has_scale = bool(rw.get("open5gs") and not rw["open5gs"].get("timed_out", True))
        surfaces_map = {
            "source": has_source,
            "config": has_config,
            "deps": has_deps,
            "certs": has_certs,
            "elf": has_elf,
            "der": has_der,
            "scale": has_scale,
        }
        surface_score = sum(1 for v in surfaces_map.values() if v) / len(surfaces_map)
        index_score = round(100.0 * (0.35 * recall + 0.25 * trap_prec + 0.25 * surface_score + 0.15 * (1.0 if det_ok else 0.0)), 1)

        overall_index.append({
            "tool_id": tid,
            "tool_name": t["name"],
            "version": t_hidden[0]["version"],
            "index_score": index_score,
            "blind_recall": round(recall, 4),
            "trap_precision": round(trap_prec, 4),
            "surface_coverage": round(surface_score, 4),
            "surfaces_passed": sum(1 for v in surfaces_map.values() if v),
            "surfaces_total": len(surfaces_map),
            "surfaces": surfaces_map,
            "deterministic": det_ok,
        })

    overall_index.sort(key=lambda x: x["index_score"], reverse=True)

    out = {
        "benchmark_version": tools_reg.get("benchmark_version", "0.1.0"),
        "suite": "public",
        "tools": tools_reg.get("tools", []),
        "overall_index": overall_index,
        "leaderboard": rows,
        "hidden_leaderboard": hidden_rows,
        "realworld": rw_res,
    }
    out_path = ROOT / "docs" / "data" / "leaderboard.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")

    # Sync README.md leaderboard table (one aggregated row per tool across all languages)
    readme_path = ROOT / "README.md"
    if readme_path.exists():
        by_tool: dict[str, dict] = {}
        for r in rows:
            tid = r["tool_id"]
            if tid not in by_tool:
                by_tool[tid] = {
                    "tool_name": r["tool_name"],
                    "version": r["version"],
                    "langs": [],
                    "plants": 0,
                    "tp": 0,
                    "fp_traps": 0,
                    "unmatched_review": 0,
                    "deterministic": True,
                    "by_level": {},
                }
            g = by_tool[tid]
            g["langs"].append(r["language"])
            g["plants"] += r["plants"]
            g["tp"] += r["tp"]
            if r["precision_vs_traps"] < 1 and r["tp"] > 0:
                g["fp_traps"] += round(r["tp"] / r["precision_vs_traps"] - r["tp"])
            g["unmatched_review"] += r["unmatched_review"]
            g["deterministic"] = g["deterministic"] and r["deterministic"]
            for lv, lv_obj in r["by_level"].items():
                cur = g["by_level"].setdefault(lv, {"total": 0, "matched": 0})
                cur["total"] += lv_obj.get("total", 0)
                cur["matched"] += lv_obj.get("matched", 0)

        md_lines = [
            "| Tool | Version | Languages | Plants | TP | Recall | Precision (vs Traps) | L1 Direct | L2–L4 | L5 Deps/Certs | Review Queue | Deterministic |",
            "| :--- | :--- | :--- | ---: | ---: | ---: | ---: | :---: | :---: | :---: | ---: | :---: |",
        ]
        for g in by_tool.values():
            l1 = _sum_level(g["by_level"], ["L1_direct"])
            l24 = _sum_level(g["by_level"], ["L2_alias", "L3_wrapper", "L4_config"])
            l5 = _sum_level(g["by_level"], ["L5_dep_artifact"])
            det_str = "Yes" if g["deterministic"] else "No"
            recall = (g["tp"] / g["plants"]) if g["plants"] else 0.0
            prec = (g["tp"] / (g["tp"] + g["fp_traps"])) if (g["tp"] + g["fp_traps"]) else 1.0
            langs_str = ", ".join(g["langs"])
            md_lines.append(
                f"| **{g['tool_name']}** | `{g['version']}` | `{langs_str}` | {g['plants']} | {g['tp']} | "
                f"**{recall*100:.1f}%** | {prec*100:.1f}% | {l1} | {l24} | {l5} | "
                f"{g['unmatched_review']} | {det_str} |"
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

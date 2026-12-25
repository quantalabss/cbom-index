from __future__ import annotations

import argparse
import json
import tempfile
from pathlib import Path

from adapters.cbomkit_theia import CbomkitTheiaAdapter
from adapters.cdxgen import CdxgenAdapter
from adapters.qcbom import QcbomAdapter
from adapters.quantumshield import QuantumShieldAdapter
from scorer.determinism import check_determinism
from scorer.match import score_findings
from scorer.normalize import parse_cbom

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    parser = argparse.ArgumentParser(description="Run cbom-index benchmark")
    parser.add_argument("--tool", choices=["qcbom", "cdxgen", "cbomkit-theia", "quantumshield", "all"], default="all")
    parser.add_argument("--suite", choices=["public", "hidden", "blind"], default="public")
    parser.add_argument("--suites-dir", type=Path, default=None, help="Override suites directory (e.g. private blind suite)")
    parser.add_argument("--keys-dir", type=Path, default=None, help="Override keys directory (required for hidden/blind suite)")
    args = parser.parse_args()

    keys_base = args.keys_dir or (ROOT / "keys" / args.suite)
    if not keys_base.exists():
        raise SystemExit(f"Keys directory not found: {keys_base}")

    adapters = []
    if args.tool in ("qcbom", "all"):
        adapters.append(QcbomAdapter())
    if args.tool in ("cdxgen", "all"):
        adapters.append(CdxgenAdapter())
    if args.tool in ("cbomkit-theia", "all"):
        adapters.append(CbomkitTheiaAdapter())
    if args.tool in ("quantumshield", "all"):
        adapters.append(QuantumShieldAdapter())

    suites_base = args.suites_dir or (ROOT / "suites" / args.suite)
    languages = sorted(
        p.stem for p in keys_base.glob("*.json")
        if (suites_base / p.stem).is_dir()
    )
    results_path = ROOT / "results" / f"{args.suite}_results.json"
    reviews_path = ROOT / "results" / f"{args.suite}_review_queue.json"
    if args.tool != "all" and results_path.exists():
        results: dict = json.loads(results_path.read_text(encoding="utf-8"))
        review_queues: dict = json.loads(reviews_path.read_text(encoding="utf-8")) if reviews_path.exists() else {"suite": args.suite, "tools": {}}
    else:
        results = {"suite": args.suite, "tools": {}}
        review_queues = {"suite": args.suite, "tools": {}}

    with tempfile.TemporaryDirectory(prefix="cbom-index-") as tmp:
        tmp_dir = Path(tmp)
        for adapter in adapters:
            tool_out: dict = {"version": adapter.pinned_version, "languages": {}}
            tool_reviews: dict = {}
            for lang in languages:
                target_dir = suites_base / lang
                key_data = json.loads((keys_base / f"{lang}.json").read_text(encoding="utf-8"))
                det = check_determinism(adapter, target_dir, tmp_dir, lang)
                if det.get("cbom_path"):
                    findings = parse_cbom(Path(det["cbom_path"]))
                    scored = score_findings(key_data["plants"], findings)
                else:
                    scored = {"error": det.get("error", "tool failed")}
                tool_reviews[lang] = scored.pop("review_queue", []) if isinstance(scored, dict) else []
                tool_out["languages"][lang] = {
                    "determinism": {k: v for k, v in det.items() if k != "cbom_path"},
                    "score": scored,
                }
            results["tools"][adapter.name] = tool_out
            review_queues["tools"][adapter.name] = tool_reviews

    out_dir = ROOT / "results"
    out_dir.mkdir(exist_ok=True)
    (out_dir / f"{args.suite}_results.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    (out_dir / f"{args.suite}_review_queue.json").write_text(json.dumps(review_queues, indent=2) + "\n", encoding="utf-8")

    # Render Markdown summary
    lines = [
        f"# cbom-index Benchmark Report ({args.suite} suite)",
        "",
        "| Tool | Version | Language | Plants | TP | Recall | Precision (vs Traps) | Conservative Precision | Unmatched (Review) | Deterministic |",
        "| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |",
    ]
    for tname, tdata in results["tools"].items():
        for lang, ldata in tdata["languages"].items():
            sc = ldata["score"]
            det_ok = "Yes" if ldata["determinism"].get("deterministic") else "No"
            if "error" in sc:
                lines.append(f"| {tname} | {tdata['version']} | {lang} | - | - | error | - | - | - | {det_ok} |")
            else:
                lines.append(
                    f"| {tname} | {tdata['version']} | {lang} | {sc['total_plants']} | {sc['true_positives']} | "
                    f"{sc['recall']*100:.1f}% | {sc['precision_vs_traps']*100:.1f}% | {sc['precision_conservative']*100:.1f}% | "
                    f"{sc['unmatched_for_review']} | {det_ok} |"
                )

    (out_dir / f"{args.suite}_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()

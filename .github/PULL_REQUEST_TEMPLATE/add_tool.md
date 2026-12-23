## Add or Update a CBOM Tool

Thank you for submitting a tool to **cbom-index**!

### Checklist
- [ ] Added/updated entry in `tools.json` (name, maintainer, repo URL, license, **exact pinned version**, supported surfaces/languages).
- [ ] Added/updated adapter in `adapters/<tool>.py` implementing `ToolAdapter` (`name`, `pinned_version`, `run(target_dir, out_path, language)`).
- [ ] Tool emits CycloneDX 1.6 JSON (or normalizes cleanly in `scorer/normalize.py` without biasing scoring).
- [ ] Ran `python3 -m scorer.run --tool <your_tool> --suite public` locally and verified `Deterministic: Yes`.
- [ ] Did **not** modify `suites/`, `keys/`, or scoring thresholds.

### Notes on Hidden Evaluation
Public CI will automatically run your adapter on `suites/public/`. Maintainers will run the pinned version on `suites/hidden/` (held in `quantalabss/cbom-index-keys`) and publish aggregate scores to the GitHub Pages leaderboard.

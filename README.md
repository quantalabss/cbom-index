# cbom-index

**cbom-index** is an open-source benchmark for evaluating how accurately Cryptographic Bill of Materials (CBOM) discovery tools detect cryptography across real-world multi-module applications — what they find, miss, and wrongly report.

> **Disclosure:** QuantaLabs Private Limited builds both **cbom-index** and **QCBOM**. To keep the benchmark fair and verifiable by outsiders, QCBOM is invoked strictly as an external binary (`0.2.0` pinned) with zero source copied, tests are never tuned to favour QCBOM, unmatched findings go to a review queue rather than automatic false positives, and hidden test keys are committed via salted SHA-256 hashes.

## Benchmark Design

### Two Test Sets
* **Public set (`suites/public/`):** Multi-module Python (`order_gateway`) and Java (`com.example.paycore`) applications with public answer keys in `keys/public/`.
* **Hidden set (`suites/hidden/`):** Multi-module Python (`telemetry_relay`) and Java (`com.example.vaultsync`) applications with **code only** in this repo; answer keys are held privately in `quantalabss/cbom-index-keys` and committed in `keys/hidden.sha256` (salted SHA-256 tied to release tag).

### Discovery Levels Covered
1. **L1 Direct calls:** Standard library & JCA/hashlib/SSL APIs.
2. **L2 Aliases & constants:** Imported constants and algorithm registries.
3. **L3 Cross-file wrappers:** Helper facades across modules/packages.
4. **L4 Config & environment driven:** JSON, `.properties`, and SSH/TLS endpoint configs.
5. **L5 Dependencies, certificates & traps:** Package manifests (`requirements.txt`, `pom.xml`), throwaway self-signed test X.509 certificates, plus **traps** (comments, disabled flags, display-only labels).

## Running the Benchmark

```bash
python3 -m scorer.run --tool all --suite public
```

Outputs are written to `results/public_report.md`, `results/public_results.json`, and `results/public_review_queue.json`. Each tool is run twice per target and compared after stripping timestamps, serial numbers, and random UUIDs to verify determinism.

## License
Apache-2.0

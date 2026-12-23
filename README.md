# cbom-index

**An open benchmark and accuracy index for Cryptographic Bill of Materials (CBOM) discovery tools.**  
Measures what CBOM scanners find, miss, and wrongly report across multi-module applications.

> **Disclosure:** QuantaLabs Private Limited builds both **cbom-index** and **QCBOM**. To keep the benchmark fair and verifiable by outsiders, QCBOM is invoked strictly as an external pinned binary (`0.2.0`) with zero source copied, tests are never tuned to favour QCBOM, unmatched findings go to a review queue rather than automatic false positives, and hidden test keys are locked via salted SHA-256 commitments before scoring.

---

## CBOM Index Leaderboard (`v0.1.0` — Public Suite)

<!-- LEADERBOARD:START -->
| Tool | Version | Language | Plants | TP | Recall | Precision (vs Traps) | L1 Direct | L2–L4 | L5 Deps/Certs | Review Queue | Deterministic |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | :---: | :---: | :---: | ---: | :---: |
| **QCBOM** | `0.2.0` | `python` | 31 | 5 | **16.1%** | 100.0% | 2/8 | 0/18 | 3/5 | 11 | Yes |
| **QCBOM** | `0.2.0` | `java` | 28 | 5 | **17.9%** | 100.0% | 3/10 | 0/15 | 2/3 | 14 | Yes |
| **OWASP CycloneDX cdxgen** | `10.11.0` | `python` | 31 | 3 | **9.7%** | 100.0% | 0/8 | 0/18 | 3/5 | 0 | Yes |
| **OWASP CycloneDX cdxgen** | `10.11.0` | `java` | 28 | 2 | **7.1%** | 100.0% | 0/10 | 0/15 | 2/3 | 0 | Yes |
| **PQCA CBOMkit-theia** | `1.3.0` | `python` | 31 | 1 | **3.2%** | 100.0% | 0/8 | 0/18 | 1/5 | 13 | No |
| **PQCA CBOMkit-theia** | `1.3.0` | `java` | 28 | 1 | **3.6%** | 100.0% | 0/10 | 0/15 | 1/3 | 6 | No |
<!-- LEADERBOARD:END -->

---

## Indexed CBOM Tools

| Tool | Maintainer | License | Pinned Version | Discovery Surfaces |
| :--- | :--- | :--- | :--- | :--- |
| [QCBOM](https://www.quantacipher.com) | QuantaLabs Private Limited | Proprietary (External Binary) | `0.2.0` | Source, dependencies, config, certificates, keys |
| [cdxgen](https://github.com/CycloneDX/cdxgen) | OWASP CycloneDX | Apache-2.0 | `10.11.0` | Dependencies, reachables, crypto libraries |
| [CBOMkit-theia](https://github.com/PQCA/cbomkit-theia) | PQCA (Linux Foundation) | Apache-2.0 | `1.3.0` | Certificates, keys, secrets, OpenSSL config |

---

## Indexing & Scoring Conditions

Every tool is evaluated under identical rules:

1. **Five Discovery Levels (`L1`–`L5`) + Traps:**
   * **L1 Direct calls:** Standard library and JCA/hashlib/SSL APIs (`MD5`, `SHA-1`, `SHA-256`, `SHA-512`, `DES-ECB`, `RSA-2048`, `EC-P256`, `TLSv1.2/1.3`, `HMAC-SHA256`, `PBKDF2`).
   * **L2 Aliases & constants:** Imported constants and algorithm registries (including `ML-KEM-768`, `ML-DSA-65`, `SLH-DSA`, `X-Wing`).
   * **L3 Cross-file wrappers:** Helper facades across modules/packages.
   * **L4 Config & environment driven:** JSON, `.properties`, and SSH/TLS endpoint configs.
   * **L5 Dependencies & certificates:** Package manifests (`requirements.txt`, `pom.xml`) and throwaway self-signed test X.509 certificates.
   * **Traps:** Comments, disabled feature flags, and display-only labels that mention crypto without executing or configuring it.
2. **Fair Unmatched Handling:**
   * Triggered **traps** count directly as **False Positives** (`Precision vs Traps`).
   * Any other unmatched finding goes to `results/<suite>_review_queue.json` for human adjudication rather than automatically penalizing precision.
3. **Determinism Check:**
   * Each tool runs twice per suite; `serialNumber`, `timestamp`, and random UUID `bom-ref`s are stripped, and normalized CycloneDX JSON SHA-256 digests must match (`Deterministic: Yes`).
4. **Two Test Sets & Tamper-Proof Hashing:**
   * **Public (`suites/public/`):** Code and answers in `keys/public/` for local testing and PR validation.
   * **Hidden (`suites/hidden/`):** Realistic neutral-named applications (`telemetry_relay`, `com.example.vaultsync`) with zero hints in code; keys live in private `quantalabss/cbom-index-keys` and are committed in `keys/hidden.sha256` (salted SHA-256 tied to `v0.1.0`).

---

## Contributing (PR Templates)

* **Add or update a CBOM tool:** Open a PR using `.github/PULL_REQUEST_TEMPLATE/add_tool.md` adding `adapters/<tool>.py` and a pinned entry in `tools.json`. Public CI runs automatically on `suites/public/`.
* **Add public test cases:** Open a PR using `.github/PULL_REQUEST_TEMPLATE/add_public_test.md` with runnable unit tests and `keys/public/<lang>.json` entries.

---

## Running Locally

```bash
python3 -m scorer.run --tool all --suite public
python3 -m scorer.export_pages
```

Outputs are written to `results/public_report.md`, `results/public_results.json`, `results/public_review_queue.json`, and `docs/data/leaderboard.json`.

## License
Apache-2.0

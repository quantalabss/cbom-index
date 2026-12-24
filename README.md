# cbom-index

**The open benchmark and accuracy index for Cryptographic Bill of Materials (CBOM) discovery tools.**  
Measures what CBOM scanners actually find, miss, and falsely flag across multi-language applications (`python`, `java`, `javascript`, `go`, `c`, `rust`) — including comment traps, aliases, wrappers, configs, dependencies, certificates, and determinism.

> **Disclosure & Integrity:** QuantaLabs Private Limited maintains both **cbom-index** and **QCBOM**. QCBOM is invoked strictly as an external pinned binary (`0.2.0`) with zero source copied, tests are never tuned to favour QCBOM, unmatched findings go to a review queue rather than automatic false positives, and hidden test keys live in a private repository (`quantalabss/cbom-index-keys`) locked via salted SHA-256 commitments in `keys/hidden.sha256`.

---

## CBOM Index Leaderboard (`v0.1.0` — Public Suite)

<!-- LEADERBOARD:START -->
| Tool | Version | Language | Plants | TP | Recall | Precision (vs Traps) | L1 Direct | L2–L4 | L5 Deps/Certs | Review Queue | Deterministic |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | :---: | :---: | :---: | ---: | :---: |
| **QCBOM** | `0.2.0` | `c` | 5 | 5 | **100.0%** | 100.0% | 4/4 | 0/0 | 1/1 | 2 | Yes |
| **QCBOM** | `0.2.0` | `go` | 5 | 4 | **80.0%** | 100.0% | 4/5 | 0/0 | 0/0 | 5 | Yes |
| **QCBOM** | `0.2.0` | `java` | 28 | 24 | **85.7%** | 96.0% | 9/10 | 13/15 | 2/3 | 29 | Yes |
| **QCBOM** | `0.2.0` | `javascript` | 7 | 6 | **85.7%** | 100.0% | 3/4 | 1/1 | 2/2 | 6 | Yes |
| **QCBOM** | `0.2.0` | `python` | 31 | 23 | **74.2%** | 95.8% | 8/8 | 12/18 | 3/5 | 33 | Yes |
| **QCBOM** | `0.2.0` | `rust` | 5 | 5 | **100.0%** | 100.0% | 5/5 | 0/0 | 0/0 | 7 | Yes |
<!-- LEADERBOARD:END -->

---

## Indexed CBOM Tools

| Tool | Maintainer | License | Pinned Version | Discovery Surfaces |
| :--- | :--- | :--- | :--- | :--- |
| [QCBOM](https://www.quantacipher.com) | QuantaLabs Private Limited | Proprietary (External Binary) | `0.2.0` | Multi-language AST, dependencies, config, certificates, keys, binaries |
| [cdxgen](https://github.com/CycloneDX/cdxgen) | OWASP CycloneDX | Apache-2.0 | `10.11.0` | Dependencies, reachables, crypto libraries |
| [CBOMkit-theia](https://github.com/PQCA/cbomkit-theia) | PQCA (Linux Foundation) | Apache-2.0 | `1.3.0` | Certificates, keys, secrets, OpenSSL config |

---

## Why cbom-index?

Real-world CBOM tools often claim high detection rates on small toy scripts while missing:
- Commented-out code (`/* MD5 is not used */`) that regex scanners falsely flag,
- Multiple algorithms on the same file or line,
- Language-specific primitives (`ecdh.X25519` / `mlkem` in Go, `RSA_generate_key_ex` in C, `generateKeyPairSync` in Node/TS, `MlKem768` / `Aes256Gcm` in Rust),
- Imported constants (`L2`), cross-file wrappers (`L3`), config files (`L4`), and package manifests/certs (`L5`).

`cbom-index` evaluates every tool under identical conditions and publishes the exact per-level breakdown, trap false positives, review queue, and determinism result.

---

## Indexing & Scoring Rules

1. **Five Discovery Levels (`L1`–`L5`) + Negative Traps:**
   * **L1 Direct calls:** Stdlib, JCA, OpenSSL EVP, RustCrypto, Go `crypto/*`, Node `crypto`, and PQC (`ML-KEM`, `ML-DSA`).
   * **L2 Aliases & constants:** Imported constants and variable aliases.
   * **L3 Cross-file wrappers:** Helper facades across modules/packages.
   * **L4 Config & environment:** JSON, `.properties`, and TLS/SSH configs.
   * **L5 Dependencies & certificates:** Package manifests (`requirements.txt`, `pom.xml`, `package.json`, `go.mod`, `Cargo.toml`, `CMakeLists.txt`) and throwaway test X.509 certificates.
   * **Traps:** Comments, disabled flags, and display-only strings that mention crypto without using it. Triggered traps count as False Positives (`Precision vs Traps`).
2. **Two Suites & Private Keys:**
   * **Public (`suites/public/`):** Code and answers in `keys/public/` across `python`, `java`, `javascript`, `go`, `c`, and `rust`.
   * **Hidden (`suites/hidden/`):** Neutral-named applications with zero hints; keys live in private `quantalabss/cbom-index-keys` and are verified against `keys/hidden.sha256`.
3. **Determinism:**
   * Each tool runs twice per suite; `serialNumber`, `timestamp`, and random UUIDs are stripped and normalized SHA-256 digests must match.

---

## Contributing (Add a Tool or Test Case)

* **Add or benchmark a CBOM tool:** Open a PR using `.github/PULL_REQUEST_TEMPLATE/add_tool.md` adding `adapters/<tool>.py` and a pinned entry in `tools.json`.
* **Add public test cases:** Open a PR using `.github/PULL_REQUEST_TEMPLATE/add_public_test.md` with runnable tests and `keys/public/<lang>.json`.

---

## Running Locally

```bash
python3 -m scorer.run --tool all --suite public
python3 -m scorer.export_pages
```

Outputs are written to `results/public_report.md`, `results/public_results.json`, `results/public_review_queue.json`, and `docs/data/leaderboard.json`.

## License
Apache-2.0

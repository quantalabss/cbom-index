# Language / Target Extension Template

Use this structure when adding future suites (`js-ts`, `go`, `c`, `rust`, `binaries`, `endpoints`):

```text
suites/<public|hidden>/<target>/
├── services/          # Multi-module application entrypoints & business logic
├── shared/            # Cross-file wrappers, constant registries, helpers
├── config/            # Config-driven algorithm/TLS/JWT selection
├── certs/             # Throwaway test certificates only (never real keys)
├── dependencies/      # Package manifests (package.json, go.mod, Cargo.toml, etc.)
└── tests/             # Runnable unit/smoke tests proving every plant builds & executes
```

Register new targets in `cbom-index-keys/planter/plant.py` and `scorer/run.py`.

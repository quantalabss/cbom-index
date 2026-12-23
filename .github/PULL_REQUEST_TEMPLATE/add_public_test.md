## Contribute Public Benchmark Test Cases

### Checklist
- [ ] Added realistic multi-module code (not 1-file toy snippets) under `suites/public/<language>/`.
- [ ] Included runnable unit/smoke tests proving every planted case compiles and executes.
- [ ] Used **only throwaway test keys/certificates** (never real secrets or credentials).
- [ ] Updated `keys/public/<language>.json` matching `keys/schema.json` (exact `file`, `line`, `asset_type`, `algorithm`, `level`, `is_trap`).
- [ ] Verified traps (`is_trap: true`) mention crypto without executing or configuring it.

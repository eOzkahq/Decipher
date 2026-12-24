# Decipher Python SDK & Tooling (`python/`)

Companion Python implementation and validation toolkit for `eOzkahq/Decipher`.

## Scope
- `decipher-py` CLI (`pip`-installable, standalone — no Go required).
- JSON Schema validator and ReDoS pattern linter for `rules/**/*.yaml`.
- Duplicate-signature detector and fuzzy/ML log matching experiments.

All implementations must conform to `../schemas/rule.schema.json` and pass the shared `../fixtures/` suite. See `#6` to get started.

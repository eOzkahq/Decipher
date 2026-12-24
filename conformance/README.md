# Shared Conformance Suite (`conformance/`)

Cross-implementation test suite verifying that Go (`cmd/decipher`), Python (`python/`), and any community implementations produce equivalent deterministic results against `../schemas/` and `../rules/`.

## Planned Suites
- `matching/` — Exact and regex matching, specificity priority, and platform filtering.
- `parsing/` — Valid, invalid, and missing-metadata YAML rule cases.
- `diagnosis/` — Output conformance against `../schemas/diagnosis.schema.json`.

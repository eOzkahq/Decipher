# DECIPHER
## Universal CLI / Shell Error Explainer & Fixer Registry

**Product Development Document (PDD)**  
**Version:** 2.0  
**Status:** Consolidated Product Scope  
**Development Model:** Open-Source First

---

# 1. Executive Summary

Decipher is an open-source, multi-language developer error intelligence ecosystem designed to identify, explain, diagnose, and recommend solutions for technical errors encountered in developer environments.

Developers frequently encounter cryptic errors originating from Git, Docker, Linux, Python, JavaScript, Rust, Go, package managers, compilers, databases, and other development tools. Decipher simplifies troubleshooting through a centralized, structured, community-maintained Error Registry.

The ecosystem consists of three independently usable components:
1. **Go CLI (`cmd/decipher/`)** — The primary, fast, standalone command-line application.
2. **Python Package (`python/`)** — A companion implementation providing CLI functionality, SDK capabilities, rule validation, ReDoS analysis, and advanced matching utilities (`decipher-py`).
3. **Web Platform (`web/`)** — A browser-based platform providing searchable registry access, rule creation, regex testing, and privacy-conscious usage analytics.

All components consume the same JSON Schema and YAML rule definitions (`schemas/` + `rules/`).

---

# 2. Product Vision & Core Principles

To establish a universal, community-powered error intelligence platform that makes technical errors understandable and actionable across developer environments.

1. Open-source first.
2. One shared registry.
3. Multiple independent implementations.
4. Offline-first diagnosis.
5. Language-independent rule definitions.
6. Community-driven development.
7. Privacy-first telemetry (opt-in only).
8. Safe remediation (no automatic execution).
9. Lightweight installation.
10. Consistent behavior across implementations.

---

# 3. Product Architecture

- **Component A — Go CLI (`cmd/decipher/`, `internal/`):** Primary standalone binary. Terminal error capture, log normalization, error extraction, rule matching, diagnosis, plain-English explanations, fix recommendations, shell integrations (`bash`, `zsh`, `PowerShell`, `fish`), optional telemetry, and controlled command execution. Python is not required to install or operate the Go CLI.
- **Component B — Python Package (`python/`):** Companion `pip install decipher-py` package. Python CLI, SDK (`from decipher import Decipher`), shared rule loading, schema validator, rule linter, ReDoS static/bounded analysis, and optional fuzzy matching.
- **Component C — Web Platform (`web/`):** Public searchable error registry, error detail pages, visual/YAML Rule Designer, bounded Live Regex Playground, and opt-in Error Hit Map (`web/frontend/` + `web/backend/`).

---

# 4. Shared Contract and Registry

Primary schemas:
- `schemas/rule.schema.json`
- `schemas/diagnosis.schema.json`
- `schemas/telemetry.schema.json`

Registry:
- `rules/<tool>/<error-id>.yaml`
- `fixtures/<tool>/<error-id>.log`
- `conformance/` (shared deterministic test suite across Go and Python)

### Example Rule Definition

```yaml
id: git-push-rejected-fetch-first

metadata:
  tool: git
  category: remote-sync
  version: 1.0.0
  severity: warning

compatibility:
  platforms:
    - linux
    - windows
    - macos

match:
  strategy: regex
  patterns:
    - "rejected.*fetch first"
    - "failed to push some refs"

diagnosis:
  title: Remote branch is ahead
  explanation: >
    The remote repository contains commits that are missing from the local branch.
  cause: >
    The local branch has not incorporated the latest remote changes.

fixes:
  - title: Rebase local branch
    commands:
      - git pull --rebase origin main
      - git push origin main
    risk: low

references:
  - https://git-scm.com/docs/git-pull

tests:
  fixtures:
    - fixtures/git/push-rejected.log
```

---

# 5. CLI Command Surface

```bash
decipher explain "permission denied"
decipher diagnose --file error.log
decipher search docker
decipher fix --preview
decipher fix --execute
decipher verify
decipher inspect
decipher history
decipher update
decipher config set telemetry on
decipher config set telemetry off
decipher doctor
decipher version
```

---

# 6. Analytics and Opt-In Error Hit Map

Telemetry is **disabled by default** (`decipher config set telemetry on` to opt in).

### Allowed Event Structure (`schemas/telemetry.schema.json`)

```json
{
  "rule_id": "git-push-rejected-fetch-first",
  "tool": "git",
  "os": "linux"
}
```

### Prohibited Information
Telemetry never collects raw terminal logs, original error messages, file paths, source code, repository URLs, command arguments, usernames, environment variables, API keys, passwords, tokens, or unmatched error output.

---

# 7. Contributor Tracks

| Track | Difficulty | Main Work |
|---|---|---|
| Registry | Beginner | Error definitions (`rules/`) & fixtures |
| Go CLI | Intermediate–Advanced | CLI and deterministic matching |
| Python | Beginner–Advanced | `decipher-py`, validator, ReDoS linter, fuzzy matching |
| Frontend | Beginner–Advanced | Explorer, Rule Designer, and Playground |
| Backend | Intermediate–Advanced | Registry APIs and aggregated telemetry |
| QA | Beginner–Intermediate | Conformance validation and regression testing |
| Documentation | Beginner | Guides, references, and examples |

---

# 8. Security and Privacy

- No automatic command execution; explicit approval and risk classification (`safe`, `low`, `moderate`, `high`, `critical`).
- Safe rule parsing, schema validation, and ReDoS detection.
- Local diagnosis by default; telemetry disabled by default; no raw log collection.
- Bounded regex execution in web playground and Python matcher.

---

# 9. Implementation Roadmap

- **Phase 0 — Shared Foundation:** Repo setup, `rule.schema.json`, `diagnosis.schema.json`, `telemetry.schema.json`, initial fixtures, governance.
- **Phase 1 — Go CLI Foundation:** Go CLI, capture, normalization, extraction, YAML loading, exact/regex matching, terminal & JSON output, `validate`/`test`.
- **Phase 2 — Python Package Foundation:** `decipher-py` package, Python CLI, shared registry loading, SDK, validator, linter, shared conformance tests.
- **Phase 3 — Registry Expansion & Quality Tools:** Git, Docker, Python, JavaScript, Linux, compiler, database rules; ReDoS linter; duplicate detection.
- **Phase 4 — Diagnosis & Remediation:** Contextual matching, optional fuzzy matching, confidence scoring, risk classification, preview & controlled execution, `verify`.
- **Phase 5 — Web Registry Platform:** Public site, searchable registry explorer, filters, detail pages, supporting API.
- **Phase 6 — Rule Designer & Playground:** Visual/YAML rule editor, live bounded regex playground, schema validation, fixture generator.
- **Phase 7 — Analytics & Ecosystem:** Opt-in telemetry, Error Hit Map, usage & registry growth analytics.

**One Registry. Multiple Implementations. One Community.**

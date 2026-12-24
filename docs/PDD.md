# DECIPHER
## Universal CLI / Shell Error Explainer & Fixer Registry

**Product Development Document (PDD)**

| Document Information | Details |
|---|---|
| Product Name | Decipher |
| Version | 1.0 |
| Document Status | Initial Product Scope |
| Product Category | Developer Tooling |
| Product Type | Open-Source CLI Utility & Multi-Surface Error Registry |
| Primary Interface | Command Line / Terminal |
| Core Languages | Go (Primary CLI), Python (SDK & Validator), TypeScript (Node CLI & Web), Rust (CLI/TUI) |
| Registry Format | YAML / JSON |
| Architecture | Modular, Rule-Driven |
| Operating Model | Offline-First |
| Development Model | Community-Driven Open Source |

---

# 1. Executive Summary

Decipher is an open-source, cross-platform command-line utility designed to identify, explain, diagnose, and recommend solutions for technical errors encountered in developer environments.

Developers regularly encounter cryptic terminal errors originating from Git, Docker, npm, pip, Linux, programming languages, compilers, databases, networking utilities, and other development tools.

Decipher introduces a centralized, structured, community-maintained Error Registry. The system uses a rule-based matching engine to identify known error signatures and map them to structured explanations and recommended fixes. Each error is maintained as an independent YAML or JSON definition, allowing developers to contribute new error definitions without modifying the core application.

### Primary Capabilities

- Terminal error identification and signature matching.
- Plain-English explanations and root cause identification.
- Recommended remediation commands with safety risk classification.
- Local offline-first error registry (`rules/<tool>/<error-id>.yaml`).
- Multi-language ecosystem: Go CLI, Python SDK/validator, and Web Registry Explorer.
- Shell integrations (`bash`, `zsh`, `fish`, `PowerShell`).
- Optional online documentation lookup and privacy-safe opt-in rule hit mapping.

---

# 2. Product Vision & Principles

**Mission:** Reduce the time and effort required to understand and resolve technical errors by providing reliable explanations, structured solutions, and reusable community-maintained knowledge.

1. **Open Source First:** The core engine and registry remain accessible and extensible.
2. **Offline First:** Known errors are diagnosed without requiring an internet connection.
3. **Rule Driven:** Known diagnoses are traceable to versioned registry definitions.
4. **Tool & Language Agnostic:** Supports errors across all languages, tools, and operating systems, while welcoming contributors in Go, Python, and Web/Frontend.
5. **Community Expandable:** New error definitions are independently contributed with zero merge conflicts.
6. **Safety First:** Recommended commands never execute silently.
7. **Lightweight:** Minimal dependencies and fast startup.
8. **Extensible:** New matching methods, tools, and integrations require no architectural restructuring.

---

# 3. Diagnosis Workflow

**Capture → Normalize → Match → Explain → Recommend → Verify**

1. **Capture:** Direct text, pasted logs, `stdin`, log files, or opt-in shell hooks.
2. **Normalize:** Strip ANSI escape codes, normalize whitespace/line endings, and mask dynamic paths/timestamps while preserving the original input.
3. **Match:** Priority order — Exact → High-specificity Regex → Contextual → Fuzzy → Optional Online Lookup.
4. **Explain:** Simple Mode (plain English) and Technical Mode (root cause, conditions, references).
5. **Recommend & Safety Check:** Classify fixes (`Recommended`, `Alternative`, `Workaround`, `Advanced`) and risk (`safe`, `low`, `moderate`, `high`, `critical`). Never auto-execute.
6. **Verify:** Optional verification commands and recovery guidance.

---

# 4. Product Architecture Overview

Decipher consists of three core systems plus a multi-surface contributor ecosystem:

1. **Core Engines (Shared Specification, Independent Implementations):**
   - `schemas/rule.schema.json` + `rules/` + `fixtures/` serve as the single, language-agnostic conformance contract.
   - **Go (`cmd/` + `internal/`):** Primary standalone CLI binary (zero runtime dependencies).
   - **Python (`python/`):** Companion `pip` SDK, rule validator, ReDoS linter, and fuzzy matcher.
   - **TypeScript (`ts/`):** `npx`-runnable CLI and shared schema types.
   - **Rust (`rust/`):** Optional high-performance native CLI and TUI implementation.
2. **Community Error Registry (`rules/` + `schemas/` + `fixtures/`):**
   - Standalone YAML/JSON definitions under `rules/<tool>/<error-id>.yaml`, validated against `schemas/rule.schema.json` and backed by anonymized fixtures under `fixtures/<tool>/`.
3. **Web Registry, Playground & Optional Intelligence Layer (`web/`):**
   - Searchable web catalog for browsing rules without installing the CLI.
   - Interactive Rule Designer / Playground to test regex patterns against sanitized logs and export valid YAML rules.
   - **Opt-In Run Counter & Error Map:** Strictly opt-in, privacy-preserving counters tracking only `{ rule_id, tool, os }` (never raw stderr, file paths, or secrets) to map the most common developer errors.
   - Optional online lookup (official docs, GitHub Issues) clearly separated from verified local rules.

---

# 5. CLI Command Specification

| Command | Responsibility |
|---|---|
| `decipher explain` | Explain a supplied error |
| `decipher diagnose` | Perform detailed diagnosis |
| `decipher fix` | Display or execute approved fixes |
| `decipher verify` | Verify a proposed resolution |
| `decipher search` | Search the registry |
| `decipher inspect` | Inspect relevant environment details |
| `decipher troubleshoot` | Start guided troubleshooting |
| `decipher history` | View previous local diagnostic sessions |
| `decipher rules` | Manage local rules |
| `decipher registry` | Manage registry sources |
| `decipher update` | Update registry |
| `decipher validate` | Validate a rule against `schemas/rule.schema.json` |
| `decipher test` | Run rule fixture tests |
| `decipher config` | Manage configuration (including opt-in telemetry) |
| `decipher doctor` | Diagnose Decipher installation |
| `decipher version` | Display version |

---

# 6. Security & Privacy Requirements

1. Local diagnosis never requires external data transmission.
2. Online lookups and rule-hit counters are strictly opt-in.
3. Sensitive information (tokens, API keys, local paths, PII) is redacted before any external submission and prohibited in `fixtures/`.
4. Commands never execute without explicit user approval.
5. Registry updates are integrity-verified and must not overwrite local user rules without an explicit policy.
6. Untrusted registry rules are schema-validated and checked against ReDoS (catastrophic backtracking).
7. Shell integrations are opt-in and non-intrusive.

---

# 7. Implementation Roadmap

- **Phase 0 — Foundation & Architecture:** Repo setup, rule schema v1, governance, CI validation, Go/Python/Web boundaries.
- **Phase 1 — Core CLI & Rule Engine:** CLI (`explain`, `diagnose`, `validate`, `test`), normalization, exact & regex matching, JSON/terminal output.
- **Phase 2 — Initial Error Registry:** Starter rule packs (Git, Docker, npm, pip, Linux, Python, Go, Rust, networking) with regression fixtures.
- **Phase 3 — Advanced Diagnosis:** Contextual & fuzzy matching, confidence scoring, root cause cascading, Simple/Technical modes.
- **Phase 4 — Remediation & Safety:** Multi-option fixes, risk classification, dry-run previews, explicit execution approval.
- **Phase 5 — Environment & Troubleshooting:** Runtime/port/permission diagnostics and guided troubleshooting.
- **Phase 6 — Shell Integration & TUI:** `bash`, `zsh`, `fish`, `PowerShell` hooks and interactive TUI.
- **Phase 7 — Web Registry, Python SDK & Online Intelligence:** Searchable web catalog, Rule Playground, opt-in hit-count mapping, Python package, and optional online lookup.

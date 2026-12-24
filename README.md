# Decipher (`eOzkahq/Decipher`)

<p align="center">
  <strong>Universal CLI / Shell Error Explainer &amp; Fixer Registry</strong><br />
  <em>Fast, offline-first terminal error matching with plain-English causes and safety-classified fixes — powered by a deterministic YAML rule registry.</em>
</p>

<p align="center">
  <a href="https://github.com/eOzkahq/Decipher/actions"><img src="https://img.shields.io/badge/CI-GitHub%20Actions-2088FF?style=flat-square&logo=githubactions&logoColor=white" alt="CI" /></a>
  <a href="https://go.dev/"><img src="https://img.shields.io/badge/CLI-Go-00ADD8?style=flat-square&logo=go&logoColor=white" alt="Go" /></a>
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/SDK-Python-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python" /></a>
  <a href="https://www.typescriptlang.org/"><img src="https://img.shields.io/badge/CLI-TypeScript-3178C6?style=flat-square&logo=typescript&logoColor=white" alt="TypeScript" /></a>
  <a href="https://www.rust-lang.org/"><img src="https://img.shields.io/badge/CLI-Rust-000000?style=flat-square&logo=rust&logoColor=white" alt="Rust" /></a>
  <a href="https://github.com/eOzkahq/Decipher/issues"><img src="https://img.shields.io/github/issues/eOzkahq/Decipher?style=flat-square&color=22c55e" alt="Issues" /></a>
  <a href="https://github.com/eOzkahq/Decipher/discussions"><img src="https://img.shields.io/github/discussions/eOzkahq/Decipher?style=flat-square&color=d4b23c" alt="Discussions" /></a>
  <a href="./LICENSE"><img src="https://img.shields.io/badge/License-Apache--2.0-211a57?style=flat-square" alt="License" /></a>
</p>

<p align="center">
  <a href="https://eozka.com" target="_blank">
    <img src="https://img.shields.io/badge/eOzka-eozka.com-%23d4b23c?style=flat-square&labelColor=%23211a57" alt="eOzka" />
  </a>
  &nbsp;
  <a href="https://discord.gg/yPtqPT9E8T" target="_blank">
    <img src="https://img.shields.io/badge/Discord-Join%20Community-%23d4b23c?style=flat-square&logo=discord&logoColor=white&labelColor=%23211a57" alt="Discord" />
  </a>
</p>

---

## Table of Contents

1. [Overview](#overview)
2. [Processing Pipeline &amp; Architecture](#processing-pipeline--architecture)
3. [Repository Layout](#repository-layout)
4. [Rule Specification](#rule-specification)
5. [CLI Command Surface](#cli-command-surface)
6. [Roadmap](#roadmap)
7. [Contributing](#contributing)
8. [Security &amp; License](#security--license)

---

## Overview

Developers regularly hit cryptic terminal errors across Git, Docker, `npm`, `pip`, Linux permissions, compilers, and databases. Sending private stack traces or local paths to external cloud services is slow and often restricted.

**Decipher** provides an offline-first, rule-driven diagnostic system:
- **Offline-First &amp; Deterministic:** Diagnoses known errors locally with zero internet dependency.
- **Safety-First:** Fixes are classified by risk (`safe`, `low`, `moderate`, `high`, `critical`) and never execute automatically without explicit user approval.
- **Zero-Conflict Registry:** Every error signature is a standalone YAML file in `rules/<tool>/<error-id>.yaml`, validated against [schemas/rule.schema.json](./schemas/rule.schema.json) and backed by anonymized fixtures.
- **Shared Specification, Multi-Language Platform:** [schemas/rule.schema.json](./schemas/rule.schema.json) + `rules/` + `fixtures/` act as the single source of truth, with independent, zero-bloat implementations in **Go** (primary binary), **Python** (`python/`), **TypeScript** (`ts/`), **Rust** (`rust/`), and a **Web Registry & Playground** (`web/`).

For the full specification, see [docs/PDD.md](./docs/PDD.md).

---

## Processing Pipeline &amp; Architecture

```mermaid
flowchart LR
    Input["Terminal / stdin / File / Shell Hook"] --> Norm["Capture & Normalize"]
    Norm --> Match["Match (Exact → Regex → Contextual → Fuzzy)"]
    Registry["rules/<tool>/<error-id>.yaml"] --> Match
    Match --> Diag["Diagnosis & Explanation (Simple / Technical)"]
    Diag --> Safety["Remediation & Safety Gate"]
    Safety --> Out["Terminal / JSON Output"]
```

---

## Repository Layout

```text
Decipher/
├── .github/                  # Workflows, issue forms, PR template, CODEOWNERS
├── cmd/decipher/             # Go CLI entrypoint (primary standalone binary)
├── internal/                 # Go core engine (capture, normalizer, matcher, safety)
├── python/                   # Python SDK, rule validator, ReDoS linter & fuzzy matcher
├── ts/                       # TypeScript / Node.js CLI (npx decipher) & shared types
├── rust/                     # Rust CLI / TUI implementation
├── web/                      # Web registry explorer, rule playground & opt-in analytics
├── rules/                    # Standalone YAML error signatures (<tool>/<error-id>.yaml)
├── fixtures/                 # Anonymized terminal logs verifying each rule
├── schemas/                  # Formal JSON Schema (rule.schema.json)
├── docs/                     # Product Development Document (PDD.md)
├── CONTRIBUTING.md
├── LICENSE                   # Apache-2.0
├── SECURITY.md
└── README.md
```

---

## Rule Specification

Each signature is defined in `rules/<tool>/<error-id>.yaml` and paired with a fixture in `fixtures/<tool>/`:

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
  patterns:
    - "rejected.*fetch first"
    - "failed to push some refs"

diagnosis:
  title: Remote branch is ahead
  cause: >
    The remote branch contains commits that are missing from your local branch.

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

## CLI Command Surface & Quick Start

Run directly from source (Go 1.22+):

```bash
# Explain a terminal error directly
go run ./cmd/decipher explain "You are in 'detached HEAD' state"

# Analyze an error log file
go run ./cmd/decipher explain --file fixtures/git/push-rejected.log

# Pipe stderr directly into Decipher
docker run -p 8080:80 nginx 2>&1 | go run ./cmd/decipher explain

# Machine-readable JSON output & rule listing
go run ./cmd/decipher explain --format json --file fixtures/docker/port-already-allocated.log
go run ./cmd/decipher list
```

---

## Roadmap

- **Phase 0 — Shared Foundation:** Rule, diagnosis, and telemetry schemas (`schemas/`), governance, CI validation.
- **Phase 1 — Go CLI Foundation:** Primary Go CLI (`explain`, `diagnose`, `validate`, `test`), normalizer, exact/regex matcher.
- **Phase 2 — Python Package Foundation:** `decipher-py` CLI & SDK, rule validator, ReDoS linter, shared `conformance/` suite.
- **Phase 3 — Registry Expansion & Quality Tools:** Git, Docker, Python, JS, Linux, compiler, and database rule packs + duplicate detection.
- **Phase 4 — Diagnosis & Remediation:** Contextual matching, optional fuzzy matching, risk classification, preview & controlled execution.
- **Phase 5 — Web Registry Platform:** Public searchable registry explorer, filters, and supporting API.
- **Phase 6 — Rule Designer & Playground:** Visual/YAML rule editor and bounded live regex playground.
- **Phase 7 — Analytics & Ecosystem:** Strictly opt-in `{ rule_id, tool, os }` telemetry and Error Hit Map.

---

## Contributing & Community

If you find **Decipher** useful, consider giving the repo a **star** or **forking** it to add your favorite error rules.

Contributions are welcome across the YAML rule registry, Go CLI, Python tooling, and Web frontend. See [CONTRIBUTING.md](./CONTRIBUTING.md) for issue assignment rules, branch setup, and pull request requirements, and [CODE_OF_CONDUCT.md](./CODE_OF_CONDUCT.md) for community standards.

---

## Security &amp; License

- **Security:** Do not open public issues for security vulnerabilities. Report them privately via [GitHub Security Advisories](https://github.com/eOzkahq/Decipher/security/advisories/new). See [SECURITY.md](./SECURITY.md).
- **License:** Licensed under the [Apache License 2.0](./LICENSE).

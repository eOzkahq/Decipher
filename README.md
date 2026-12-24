# Decipher (`eOzkahq/Decipher`)

<p align="center">
  <strong>Universal CLI / Shell Error Explainer &amp; Fixer Registry</strong><br />
  <em>Fast, offline-first terminal error matching with plain-English causes and copy-paste fixes — powered by a deterministic YAML rule registry.</em>
</p>

<p align="center">
  <a href="https://github.com/eOzkahq/Decipher/actions"><img src="https://img.shields.io/badge/CI-GitHub%20Actions-2088FF?style=flat-square&logo=githubactions&logoColor=white" alt="CI" /></a>
  <a href="https://go.dev/"><img src="https://img.shields.io/badge/CLI-Go-00ADD8?style=flat-square&logo=go&logoColor=white" alt="Go" /></a>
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
2. [Architecture &amp; Repository Layout](#architecture--repository-layout)
3. [Rule Specification](#rule-specification)
4. [Roadmap](#roadmap)
5. [Contributing](#contributing)
6. [Security &amp; License](#security--license)

---

## Overview

Cryptic terminal errors across Docker, Git, `npm`, `pip`, Linux permissions, and compiler toolchains slow down daily engineering workflows. Sending private stack traces, local paths, or environment output to external cloud services is often neither desirable nor permitted.

**Decipher** solves this locally:
- **Offline-First &amp; Deterministic:** Matches stderr and terminal logs against a versioned local rule registry with sub-millisecond execution and zero external API dependencies.
- **Privacy-Preserving:** Terminal output, file paths, and environment variables stay on your machine.
- **Fixture-Verified:** Every rule is backed by an anonymized terminal log fixture and validated in CI against ReDoS and schema regressions.
- **Modular Registry:** Each error signature lives in its own standalone file (`rules/<tool>/<error-id>.yaml`), enabling independent rule additions without merge conflicts.

---

## Architecture &amp; Repository Layout

```mermaid
flowchart LR
    Term["Terminal / Piped stderr / Shell Hook"] --> CLI["Decipher CLI"]
    CLI --> Engine["Matcher Engine (Regex + Fuzzy)"]
    Registry["rules/<tool>/<error-id>.yaml"] --> Engine
    Engine --> Out["Plain-English Cause + Verified Fix"]
```

```text
Decipher/
├── .github/
│   ├── CODEOWNERS
│   ├── ISSUE_TEMPLATE/
│   ├── PULL_REQUEST_TEMPLATE.md
│   └── workflows/
├── rules/                  # Standalone YAML error signatures (<tool>/<error-id>.yaml)
├── tests/
│   └── fixtures/           # Anonymized terminal logs verifying each rule
├── cmd/                    # CLI entrypoint
├── internal/               # Rule loader, matcher engine, formatters, shell hooks
├── CONTRIBUTING.md
├── LICENSE                 # Apache-2.0
├── SECURITY.md
└── README.md
```

---

## Rule Specification

Each signature is defined as a self-contained YAML file under `rules/<tool>/<error-id>.yaml`:

```yaml
id: git/detached-head
tool: git
title: Detached HEAD State
pattern: "You are in 'detached HEAD' state"
cause: >
  You checked out a specific commit, tag, or remote branch directly instead of a
  local branch. New commits created here are not attached to any branch.
fix:
  summary: Create a new branch from your current commit, or switch back to main.
  commands:
    - git switch -c my-new-branch
    - git switch main
tags: [git, branch, head]
```

---

## Roadmap

- **`v0.1.0`** — Foundation, rule YAML schema, validator, and core CLI.
- **`v0.2.0`** — Core rule registry (Git, Docker, `npm`, `pip`, Linux permissions).
- **`v0.3.0`** — Fuzzy log matching and shell hook integrations (`zsh`, `bash`, `PowerShell`).
- **`v0.4.0`** — Optional web registry lookup and interactive TUI.
- **`v1.0.0`** — Production release.

---

## Contributing

Contributions are welcome across both the rule registry and the core engine. See [CONTRIBUTING.md](./CONTRIBUTING.md) for issue assignment rules, branch setup, and pull request requirements.

---

## Security &amp; License

- **Security:** Do not open public issues for security vulnerabilities. Report them privately via [GitHub Security Advisories](https://github.com/eOzkahq/Decipher/security/advisories/new). See [SECURITY.md](./SECURITY.md).
- **License:** Licensed under the [Apache License 2.0](./LICENSE).

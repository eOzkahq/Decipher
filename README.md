# Decipher (`eOzkahq/Decipher`)

<p align="center">
  <strong>Universal CLI / Shell Error Explainer & Fixer Registry</strong><br />
  <em>Fast, offline-first terminal error matching with plain-English causes and copy-paste fixes — powered by a community-driven YAML rule registry.</em>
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

## Why Decipher?

When a command fails in your terminal—Docker, Git, `npm`, `pip`, Linux permissions, or a compiler trace—you shouldn't have to paste private logs into a cloud LLM or dig through 12 forum threads.

**Decipher** is:
- **Offline-First & Instant:** Runs locally against a deterministic rule registry with zero API latency.
- **Privacy-Safe:** Your terminal logs, file paths, and tokens never leave your machine.
- **Zero-Hallucination:** Every explanation and fix is human-reviewed and backed by a test log fixture.
- **Built for Scale:** Every error signature is a standalone file in `rules/<tool>/<error-id>.yaml`, so contributors can add rules independently with zero merge conflicts.

---

## Architecture

```mermaid
flowchart LR
    Term["Terminal / Piped stderr / Shell Hook"] --> CLI["Decipher CLI"]
    CLI --> Engine["Matcher Engine (Regex + Fuzzy)"]
    Registry["rules/<tool>/<error-id>.yaml"] --> Engine
    Engine --> Out["Plain-English Cause + Copy-Paste Fix"]
```

### Planned Repository Layout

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

## Example Rule Format

```yaml
id: git/detached-head
tool: git
title: Detached HEAD State
pattern: 'You are in ''detached HEAD'' state'
cause: >
  You checked out a specific commit, tag, or remote branch directly instead of a
  local branch. New commits here are not attached to any branch.
fix:
  summary: Create a new branch from your current commit, or switch back to main.
  commands:
    - git switch -c my-new-branch
    - git switch main
tags: [git, branch, head]
```

---

## Contributing (Winter of Code & Open Source)

We welcome both first-time and experienced contributors:

- **Beginner PRs:** Add a new error signature in `rules/<tool>/<error-id>.yaml` along with an anonymized sample log in `tests/fixtures/`.
- **Advanced PRs:** Fuzzy log matching, regex/AST engine optimization, shell hook integration (`zsh`, `bash`, `PowerShell`), TUI mode, and web lookup.

Before picking up an issue, please read [CONTRIBUTING.md](./CONTRIBUTING.md):
1. Comment on an issue and wait to be assigned (**1 issue at a time**).
2. Open **1 focused PR per issue** with `Closes #N`.
3. Never commit real credentials or un-anonymized logs in test fixtures.

---

## Security & License

- **Security:** Do not open public issues for vulnerabilities. Report them privately via [GitHub Security Advisories](https://github.com/eOzkahq/Decipher/security/advisories/new). See [SECURITY.md](./SECURITY.md).
- **License:** Licensed under the [Apache License 2.0](./LICENSE).

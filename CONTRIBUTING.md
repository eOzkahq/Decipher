# Contributing to Decipher

Thanks for contributing to **Decipher** (`eOzkahq/Decipher`). This guide explains how to pick up an issue, add new error rules, and submit a pull request.

## Picking Up an Issue

- Comment on an open issue first and wait to be assigned before starting work.
- **One assigned issue per person at a time.**
- An assigned issue with no activity for 2 weeks may be unassigned so others can pick it up.

## Before You Start

- Search open issues and pull requests first to avoid duplicate work.
- If two pull requests solve the same issue, the earlier one gets priority.
- Open an issue or start a Discussion before changing the rule YAML schema, matching engine behavior, or core CLI flags.

## Getting the Code

1. Fork the repository on GitHub, then clone your fork:

   ```bash
   git clone https://github.com/<your-username>/Decipher.git
   cd Decipher
   ```

2. Add the upstream repository:

   ```bash
   git remote add upstream https://github.com/eOzkahq/Decipher.git
   ```

3. Create a branch from an up-to-date `main`:

   ```bash
   git checkout main
   git pull upstream main
   git checkout -b <your-branch-name>
   ```

## Adding a Rule (`rules/<tool>/<error-id>.yaml`)

Every error signature lives in its own standalone file under `rules/<tool>/<error-id>.yaml` (for example, `rules/git/detached-head.yaml`).

When adding a new rule:
- Keep the regex/pattern linear-time (avoid nested quantifiers that could cause ReDoS).
- Write a clear, plain-English cause and a safe, copy-pasteable fix.
- Include a matching anonymized sample log fixture in `tests/fixtures/<tool>/<error-id>.log`.
- Never include real tokens, emails, hostnames, or user paths in sample logs.

## Pull Requests

- **One issue per pull request.** Keep changes small and focused.
- Use a conventional PR title, e.g. `feat(rules): add git detached-head rule`, `fix(cli): handle empty stdin`, or `docs: update shell hook setup`.
- Put `Closes #N` in the PR description so the linked issue closes automatically on merge.
- Fill out the PR template (`How It Works`, `Files Changed`, `Verification`).
- Recommended (not mandatory): sign off commits with DCO (`git commit -s`).

## CI, eOzka Bot, and Review

- CI for first-time contributors requires maintainer approval before running.
- `eOzka Bot` handles PR triage, CLA checks, and `/review` feedback on pull requests.
- If a maintainer is waiting on you, the `waiting-on-author` workflow sends a reminder after inactivity; replying or pushing a commit resets the timer.

## Security

- Never commit secrets, tokens, or un-anonymized logs in `tests/fixtures/`.
- Report security vulnerabilities privately via [GitHub Security Advisories](https://github.com/eOzkahq/Decipher/security/advisories/new).

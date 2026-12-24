# Contributing to Decipher

Thanks for helping. This page covers how to pick up work and what a pull request needs before it can be merged.

## Picking up an issue

- Comment on the issue first and wait to be assigned before you start.
- One assigned issue per person at a time.
- An assigned issue with no activity for 2 weeks may be reassigned.

## Before you start

- Search open issues and pull requests first; someone may already be working on it.
- If two pull requests fix the same thing, the earlier one gets priority.
- Open an issue to discuss first before changing the rule YAML schema, matcher engine behavior, or core CLI flags.

## Getting the code

1. Fork the repository on GitHub, then clone your fork:

   ```bash
   git clone https://github.com/<your-username>/Decipher.git
   cd Decipher
   ```

2. Add the original repository as `upstream`:

   ```bash
   git remote add upstream https://github.com/eOzkahq/Decipher.git
   ```

3. Create a branch from an up-to-date `main`:

   ```bash
   git checkout main
   git pull upstream main
   git checkout -b <your-branch-name>
   ```

## Adding a rule

Every error signature lives in its own standalone file under `rules/<tool>/<error-id>.yaml` (for example, `rules/git/detached-head.yaml`).

- Keep regex patterns linear-time (no nested quantifiers that could trigger ReDoS).
- Provide a clear plain-English cause and safe, copy-pasteable fix commands.
- Include a matching anonymized log fixture in `tests/fixtures/<tool>/<error-id>.log`.

## Setup and checks

Run the same checks that CI runs before opening a pull request:

```bash
go test ./...
```

All tests and rule validations must pass before a pull request can be merged.

## Pull requests

- Keep each pull request small and focused: one issue per pull request.
- Bug fixes and new rules need unit or fixture tests that fail without the change.
- Use a conventional title, e.g. `feat(rules): add git detached-head rule`, `fix(cli): handle empty stdin`, or `docs: update shell hook setup`.
- Put `Closes #N` in the description so the issue closes when the pull request is merged.
- Follow the PR template (`How It Works`, `Files Changed`, `Verification` with actual commands run).
- Recommended (not mandatory): sign off commits with DCO (`git commit -s`).

## CI, eOzka Bot, and review

- CI for first-time contributors requires maintainer approval before running.
- `eOzka Bot` runs PR triage, CLA checks, and `/review` feedback on pull requests.
- When a maintainer is waiting for you to reply or push, the `waiting-on-author` workflow tracks inactivity and posts follow-up reminders. Replying or pushing stops the clock.

## Security and test fixtures

- Never commit real tokens, emails, hostnames, or un-anonymized user paths in `tests/fixtures/`.
- Do not open public issues for security vulnerabilities. Report them privately via [GitHub Security Advisories](https://github.com/eOzkahq/Decipher/security/advisories/new).

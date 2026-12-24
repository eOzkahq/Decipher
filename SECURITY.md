# Security Policy

## Supported Versions

| Version | Supported |
| :--- | :--- |
| `0.1.x` | Yes |
| `< 0.1.0` | No |

## Reporting a Vulnerability

Please **do not** open a public GitHub issue for security vulnerabilities.

Report vulnerabilities privately through GitHub Security Advisories:
- https://github.com/eOzkahq/Decipher/security/advisories/new

### Response Targets
- **Acknowledgement:** Within 48 hours of report submission.
- **Triage & Assessment:** Within 5 business days.
- **Coordinated Fix & Advisory:** Patched and released before public disclosure.

## Security Boundaries & In-Scope Threats

`eOzkahq/Decipher` parses untrusted terminal output, compiler traces, and community-contributed rule definitions. The following threat classes are explicitly in scope:

1. **Command & Shell Injection:** Any path where raw terminal output or a rule's `fix` suggestion is executed automatically by a shell hook (`zsh`, `bash`, `PowerShell`) without explicit user confirmation, or where unescaped log content breaks out of output formatting.
2. **Secret & PII Leakage:** Unintended transmission of local environment variables, tokens, or file paths during optional web lookups, or un-anonymized credentials committed inside `tests/fixtures/`.
3. **ReDoS (Catastrophic Backtracking):** Regex patterns inside `rules/<tool>/<error-id>.yaml` that cause exponential matching time on large or malformed terminal logs.
4. **Unsafe Rule Payloads:** Rule YAML files that attempt unsafe deserialization, path traversal, or suggest destructive/obfuscated commands.

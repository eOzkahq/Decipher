"""Command-line interface for decipher-py."""

import argparse
from dataclasses import asdict
import json
from pathlib import Path
import sys
from typing import List, Optional

from decipher.loader import load_rules
from decipher.matcher import Decipher
from decipher.validator import validate_rules_dir

VERSION = "0.1.0-alpha"


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="decipher-py", description="Offline-first CLI error explainer")
    sub = parser.add_subparsers(dest="command")

    explain_p = sub.add_parser("explain", help="Explain an error from text, --file, or stdin")
    explain_p.add_argument("text", nargs="*", help="Error text to explain")
    explain_p.add_argument("--file", default="", help="Path to error log file")
    explain_p.add_argument("--rules", default="rules", help="Path to rules directory")
    explain_p.add_argument("--format", choices=["text", "json"], default="text", help="Output format")

    val_p = sub.add_parser("validate", help="Validate YAML rules against schema and ReDoS checks")
    val_p.add_argument("--rules", default="rules", help="Path to rules directory")
    val_p.add_argument("--schema", default="schemas/rule.schema.json", help="Path to rule JSON schema")

    list_p = sub.add_parser("list", help="List available rules")
    list_p.add_argument("--rules", default="rules", help="Path to rules directory")

    sub.add_parser("version", help="Print version")
    return parser


def _cmd_explain(args: argparse.Namespace) -> int:
    if args.file:
        raw_input = Path(args.file).read_text(encoding="utf-8")
    elif args.text:
        raw_input = " ".join(args.text)
    elif not sys.stdin.isatty():
        raw_input = sys.stdin.read()
    else:
        print("no error input provided (pass text, --file, or pipe stdin)", file=sys.stderr)
        return 1

    if not raw_input.strip():
        print("no error input provided", file=sys.stderr)
        return 1

    engine = Decipher(args.rules)
    matches = engine.explain_all(raw_input)

    if args.format == "json":
        print(json.dumps([asdict(m) for m in matches], indent=2))
        return 0 if matches else 2

    if not matches:
        print("No matching rule found in local registry.")
        return 2

    for idx, diag in enumerate(matches):
        if idx > 0:
            print("\n---")
        print(f"[{diag.tool}] {diag.title} ({diag.rule_id})")
        print(f"Cause: {diag.cause}")
        if diag.fixes:
            print("Recommended Fixes:")
            for fix in diag.fixes:
                print(f"  - {fix.title} [risk: {fix.risk}]")
                for cmd in fix.commands:
                    print(f"      $ {cmd}")
    return 0


def _cmd_validate(args: argparse.Namespace) -> int:
    report = validate_rules_dir(args.rules, schema_path=args.schema)
    for issue in report.issues:
        print(f"[{issue.level}] {issue.file}: {issue.message}", file=sys.stderr)
    if not report.ok:
        return 1
    print(f"Validated {report.checked_files} rule(s) successfully.")
    return 0


def _cmd_list(args: argparse.Namespace) -> int:
    for rule in load_rules(args.rules):
        print(f"{rule.id:<32} [{rule.tool}] {rule.title}")
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    """Run the decipher-py CLI and return an exit status code."""
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.command == "version":
        print(f"decipher-py {VERSION}")
        return 0
    if args.command == "explain":
        return _cmd_explain(args)
    if args.command == "validate":
        return _cmd_validate(args)
    if args.command == "list":
        return _cmd_list(args)

    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())

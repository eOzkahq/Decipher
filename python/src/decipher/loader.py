"""YAML rule loader for rules/<tool>/<error-id>.yaml."""

from pathlib import Path
from typing import List
import yaml

from decipher.models import Fix, Rule


def parse_rule_file(path: Path) -> Rule:
    """Parse a single YAML rule file into a Rule dataclass."""
    with path.open("r", encoding="utf-8") as fh:
        data = yaml.safe_load(fh)

    if not isinstance(data, dict) or not data.get("id"):
        raise ValueError(f"Invalid rule file (missing id): {path}")

    meta = data.get("metadata") or {}
    compat = data.get("compatibility") or {}
    match = data.get("match") or {}
    diag = data.get("diagnosis") or {}
    tests = data.get("tests") or {}

    patterns = list(match.get("patterns") or [])
    if not patterns:
        raise ValueError(f"Rule {data['id']} has no match.patterns")

    fixes = [
        Fix(
            title=item["title"],
            commands=list(item.get("commands") or []),
            risk=item.get("risk", "safe"),
            category=item.get("category", "recommended"),
        )
        for item in (data.get("fixes") or [])
    ]

    return Rule(
        id=data["id"],
        tool=meta.get("tool", ""),
        category=meta.get("category", ""),
        severity=meta.get("severity", "error"),
        title=diag.get("title", ""),
        explanation=str(diag.get("explanation", "")).strip(),
        cause=str(diag.get("cause", "")).strip(),
        patterns=patterns,
        strategy=match.get("strategy", "regex"),
        platforms=list(compat.get("platforms") or []),
        fixes=fixes,
        references=list(data.get("references") or []),
        fixtures=list(tests.get("fixtures") or []),
        source_file=path.as_posix(),
    )


def load_rules(rules_dir: str | Path) -> List[Rule]:
    """Recursively load and sort all YAML rules under rules_dir."""
    root = Path(rules_dir)
    if not root.exists():
        raise FileNotFoundError(f"Rules directory not found: {root}")

    paths = sorted(
        p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in {".yaml", ".yml"}
    )
    rules = [parse_rule_file(p) for p in paths]
    rules.sort(key=lambda r: r.id)
    return rules

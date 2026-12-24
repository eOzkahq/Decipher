"""Schema validator, duplicate ID detector, and RE2/ReDoS static linter."""

from dataclasses import dataclass, field
import json
from pathlib import Path
import re
from typing import Dict, List, Optional, Set
import yaml

try:
    from jsonschema import validate as jsonschema_validate
except ImportError:  # pragma: no cover
    jsonschema_validate = None

_LOOKAROUND_RE = re.compile(r"\(\?(?:=|!|<=|<!)")
_BACKREF_RE = re.compile(r"\\[1-9]")
_NESTED_QUANTIFIER_RE = re.compile(r"\([^)]*[+*][^)]*\)[+*?{]")


@dataclass
class ValidationIssue:
    """Single validation or lint finding for a rule file."""

    file: str
    message: str
    level: str = "error"


@dataclass
class ValidationReport:
    """Aggregated validation result across one or more rule files."""

    checked_files: int = 0
    issues: List[ValidationIssue] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not any(i.level == "error" for i in self.issues)


def check_pattern_safety(pattern: str) -> List[str]:
    """Check a regex pattern for RE2 portability and ReDoS backtracking risks."""
    errors: List[str] = []
    if _LOOKAROUND_RE.search(pattern):
        errors.append(f"non-RE2 lookaround not allowed in shared rules: {pattern!r}")
    if _BACKREF_RE.search(pattern):
        errors.append(f"non-RE2 backreference not allowed in shared rules: {pattern!r}")
    if _NESTED_QUANTIFIER_RE.search(pattern):
        errors.append(f"potential ReDoS nested quantifier detected: {pattern!r}")
    try:
        re.compile(pattern)
    except re.error as exc:
        errors.append(f"invalid regex {pattern!r}: {exc}")
    return errors


def validate_rule_data(
    data: object,
    source_path: Path,
    schema: Optional[Dict[str, object]] = None,
    repo_root: Optional[Path] = None,
) -> List[ValidationIssue]:
    """Validate parsed rule YAML data against schema, regex safety, and fixtures."""
    issues: List[ValidationIssue] = []
    file_label = source_path.as_posix()

    if not isinstance(data, dict):
        return [ValidationIssue(file=file_label, message="rule root must be a YAML mapping")]

    if schema is not None and jsonschema_validate is not None:
        try:
            jsonschema_validate(instance=data, schema=schema)
        except Exception as exc:
            issues.append(ValidationIssue(file=file_label, message=f"schema error: {exc}"))

    patterns = (data.get("match") or {}).get("patterns") or []
    for pat in patterns:
        for err in check_pattern_safety(str(pat)):
            issues.append(ValidationIssue(file=file_label, message=err))

    if repo_root is not None:
        fixtures = (data.get("tests") or {}).get("fixtures") or []
        for fx in fixtures:
            if not (repo_root / str(fx)).is_file():
                issues.append(
                    ValidationIssue(file=file_label, message=f"missing fixture: {fx}")
                )

    return issues


def validate_rules_dir(
    rules_dir: str | Path,
    schema_path: Optional[str | Path] = None,
    repo_root: Optional[str | Path] = None,
) -> ValidationReport:
    """Validate all YAML rules under rules_dir for schema, uniqueness, and ReDoS."""
    root = Path(rules_dir)
    if not root.exists():
        raise FileNotFoundError(f"Rules directory not found: {root}")

    schema: Optional[Dict[str, object]] = None
    if schema_path is not None and Path(schema_path).is_file():
        schema = json.loads(Path(schema_path).read_text(encoding="utf-8"))

    base_root = Path(repo_root) if repo_root is not None else root.parent
    report = ValidationReport()
    seen_ids: Set[str] = set()

    paths = sorted(
        p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in {".yaml", ".yml"}
    )
    for path in paths:
        report.checked_files += 1
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        report.issues.extend(
            validate_rule_data(data, path, schema=schema, repo_root=base_root)
        )
        if isinstance(data, dict) and data.get("id"):
            rule_id = str(data["id"])
            if rule_id in seen_ids:
                report.issues.append(
                    ValidationIssue(
                        file=path.as_posix(),
                        message=f"duplicate rule id: {rule_id}",
                    )
                )
            seen_ids.add(rule_id)

    return report

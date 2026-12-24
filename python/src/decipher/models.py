"""Data models matching schemas/rule.schema.json and schemas/diagnosis.schema.json."""

from dataclasses import dataclass, field
from typing import List


@dataclass
class Fix:
    """Single safety-classified remediation option."""

    title: str
    commands: List[str]
    risk: str = "safe"
    category: str = "recommended"


@dataclass
class Rule:
    """Parsed error signature definition from rules/<tool>/<error-id>.yaml."""

    id: str
    tool: str
    category: str
    severity: str
    title: str
    cause: str
    patterns: List[str]
    strategy: str = "regex"
    explanation: str = ""
    platforms: List[str] = field(default_factory=list)
    fixes: List[Fix] = field(default_factory=list)
    references: List[str] = field(default_factory=list)
    fixtures: List[str] = field(default_factory=list)
    source_file: str = ""


@dataclass
class Diagnosis:
    """Canonical diagnosis output produced by matching engines."""

    rule_id: str
    tool: str
    title: str
    cause: str
    explanation: str = ""
    fixes: List[Fix] = field(default_factory=list)
    references: List[str] = field(default_factory=list)
    approximate: bool = False

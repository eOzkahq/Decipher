"""Decipher Python SDK & CLI entrypoint."""

from dataclasses import dataclass, field
from typing import List

VERSION = "0.1.0-alpha"


@dataclass
class Fix:
    title: str
    commands: List[str]
    risk: str = "safe"
    category: str = "recommended"


@dataclass
class Diagnosis:
    rule_id: str
    tool: str
    title: str
    cause: str
    fixes: List[Fix] = field(default_factory=list)


def main() -> None:
    print(f"decipher-py {VERSION}")

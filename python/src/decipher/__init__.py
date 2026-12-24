"""Decipher Python SDK & CLI entrypoint."""

from decipher.loader import load_rules, parse_rule_file
from decipher.matcher import Decipher, match_rules, to_diagnosis
from decipher.models import Diagnosis, Fix, Rule
from decipher.normalizer import normalize
from decipher.validator import (
    ValidationIssue,
    ValidationReport,
    check_pattern_safety,
    validate_rule_data,
    validate_rules_dir,
)

VERSION = "0.1.0-alpha"

__all__ = [
    "VERSION",
    "Decipher",
    "Diagnosis",
    "Fix",
    "Rule",
    "ValidationIssue",
    "ValidationReport",
    "check_pattern_safety",
    "load_rules",
    "match_rules",
    "normalize",
    "parse_rule_file",
    "to_diagnosis",
    "validate_rule_data",
    "validate_rules_dir",
]


def main() -> None:
    """Print the current decipher-py version."""
    print(f"decipher-py {VERSION}")

"""Deterministic rule matching engine and Python SDK."""

from pathlib import Path
import re
from typing import List, Optional, Sequence

from decipher.loader import load_rules
from decipher.models import Diagnosis, Rule
from decipher.normalizer import normalize


def _rule_matches(rule: Rule, normalized_input: str) -> bool:
    if rule.strategy == "exact":
        return any(pattern in normalized_input for pattern in rule.patterns)
    return any(re.search(pattern, normalized_input) is not None for pattern in rule.patterns)


def match_rules(
    rules: Sequence[Rule],
    raw_input: str,
    platform: Optional[str] = None,
) -> List[Rule]:
    """Return all rules matching normalized input, optionally filtered by platform."""
    normalized = normalize(raw_input)
    if not normalized:
        return []

    matched: List[Rule] = []
    for rule in rules:
        if platform and rule.platforms and platform not in rule.platforms:
            continue
        if _rule_matches(rule, normalized):
            matched.append(rule)
    return matched


def to_diagnosis(rule: Rule) -> Diagnosis:
    """Convert a matched Rule into a canonical Diagnosis object."""
    return Diagnosis(
        rule_id=rule.id,
        tool=rule.tool,
        title=rule.title,
        cause=rule.cause,
        explanation=rule.explanation,
        fixes=list(rule.fixes),
        references=list(rule.references),
        approximate=False,
    )


class Decipher:
    """High-level SDK entrypoint for offline error diagnosis."""

    def __init__(self, rules_dir: str | Path = "rules") -> None:
        self.rules: List[Rule] = load_rules(rules_dir)

    def explain_all(
        self,
        raw_input: str,
        platform: Optional[str] = None,
    ) -> List[Diagnosis]:
        """Return all matching Diagnosis objects for the given error text."""
        matched = match_rules(self.rules, raw_input, platform=platform)
        return [to_diagnosis(r) for r in matched]

    def explain(
        self,
        raw_input: str,
        platform: Optional[str] = None,
    ) -> Optional[Diagnosis]:
        """Return the top matching Diagnosis, or None if no rule matches."""
        results = self.explain_all(raw_input, platform=platform)
        return results[0] if results else None

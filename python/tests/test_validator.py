"""Unit tests for decipher.validator and ReDoS/RE2 static checks."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from decipher.validator import (
    check_pattern_safety,
    validate_rule_data,
    validate_rules_dir,
)


class TestValidator(unittest.TestCase):
    def test_validates_repository_rules(self) -> None:
        repo_root = Path(__file__).resolve().parents[2]
        report = validate_rules_dir(
            repo_root / "rules",
            schema_path=repo_root / "schemas" / "rule.schema.json",
            repo_root=repo_root,
        )
        self.assertGreaterEqual(report.checked_files, 3)
        self.assertTrue(report.ok, f"Unexpected issues: {report.issues}")

    def test_rejects_redos_nested_quantifier(self) -> None:
        errors = check_pattern_safety(r"(a+)+$")
        self.assertTrue(any("ReDoS" in e for e in errors))

    def test_rejects_non_re2_lookaround_and_backref(self) -> None:
        look_errors = check_pattern_safety(r"(?=foo)bar")
        self.assertTrue(any("lookaround" in e for e in look_errors))

        backref_errors = check_pattern_safety(r"(foo)\1")
        self.assertTrue(any("backreference" in e for e in backref_errors))

    def test_detects_missing_fixture(self) -> None:
        repo_root = Path(__file__).resolve().parents[2]
        sample = {
            "id": "sample-rule",
            "match": {"patterns": ["boom"]},
            "tests": {"fixtures": ["fixtures/missing.log"]},
        }
        issues = validate_rule_data(sample, Path("rules/sample.yaml"), repo_root=repo_root)
        self.assertTrue(any("missing fixture" in i.message for i in issues))


if __name__ == "__main__":
    unittest.main()

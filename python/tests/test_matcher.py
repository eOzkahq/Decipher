"""Unit and fixture conformance tests for decipher.matcher."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from decipher.loader import load_rules
from decipher.matcher import Decipher, match_rules
from decipher.models import Rule


class TestMatcherConformance(unittest.TestCase):
    def test_all_rules_match_their_fixtures(self) -> None:
        repo_root = Path(__file__).resolve().parents[2]
        rules = load_rules(repo_root / "rules")
        self.assertGreaterEqual(len(rules), 3)

        for rule in rules:
            self.assertTrue(rule.fixtures, f"Rule {rule.id} has no fixtures")
            for rel_path in rule.fixtures:
                content = (repo_root / rel_path).read_text(encoding="utf-8")
                matched = match_rules([rule], content)
                self.assertEqual(
                    len(matched),
                    1,
                    f"Rule {rule.id} failed to match fixture {rel_path}",
                )

    def test_sdk_explain_and_platform_filter(self) -> None:
        repo_root = Path(__file__).resolve().parents[2]
        engine = Decipher(repo_root / "rules")

        diag = engine.explain("fatal: You are in 'detached HEAD' state")
        self.assertIsNotNone(diag)
        assert diag is not None
        self.assertEqual(diag.rule_id, "git-detached-head")
        self.assertTrue(diag.fixes)

        self.assertIsNone(engine.explain("completely unknown error xyz123"))

    def test_exact_strategy_and_platform_exclusion(self) -> None:
        rule = Rule(
            id="exact-sample",
            tool="git",
            category="test",
            severity="warning",
            title="Exact",
            cause="Cause",
            patterns=["exact.literal"],
            strategy="exact",
            platforms=["linux"],
        )
        self.assertEqual(len(match_rules([rule], "hit exact.literal here", platform="linux")), 1)
        self.assertEqual(len(match_rules([rule], "hit exactXliteral here", platform="linux")), 0)
        self.assertEqual(len(match_rules([rule], "hit exact.literal here", platform="windows")), 0)


if __name__ == "__main__":
    unittest.main()

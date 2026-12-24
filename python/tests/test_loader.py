"""Unit tests for decipher.normalizer and decipher.loader."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from decipher.loader import load_rules
from decipher.normalizer import normalize


class TestNormalizer(unittest.TestCase):
    def test_strips_ansi_and_normalizes_crlf(self) -> None:
        raw = "\x1b[31merror:\x1b[0m failed to push\r\nline two\r\n  "
        self.assertEqual(normalize(raw), "error: failed to push\nline two")


class TestLoader(unittest.TestCase):
    def test_loads_repository_rules(self) -> None:
        repo_root = Path(__file__).resolve().parents[2]
        rules = load_rules(repo_root / "rules")
        self.assertGreaterEqual(len(rules), 3)
        ids = {r.id for r in rules}
        self.assertIn("git-detached-head", ids)
        self.assertIn("docker-port-already-allocated", ids)

    def test_missing_rules_dir_raises(self) -> None:
        with self.assertRaises(FileNotFoundError):
            load_rules("nonexistent-rules-dir")


if __name__ == "__main__":
    unittest.main()

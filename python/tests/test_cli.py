"""Unit tests for decipher.cli."""

from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from decipher.cli import main


class TestCLI(unittest.TestCase):
    def setUp(self) -> None:
        self.repo_root = Path(__file__).resolve().parents[2]
        self.rules_dir = str(self.repo_root / "rules")
        self.schema_path = str(self.repo_root / "schemas" / "rule.schema.json")

    def test_explain_json_and_unknown_exit_code(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = main(["explain", "--rules", self.rules_dir, "--format", "json", "You are in 'detached HEAD' state"])
        self.assertEqual(code, 0)
        payload = json.loads(buf.getvalue())
        self.assertEqual(payload[0]["rule_id"], "git-detached-head")

        unknown_buf = io.StringIO()
        with redirect_stdout(unknown_buf):
            miss_code = main(["explain", "--rules", self.rules_dir, "unknown xyz123"])
        self.assertEqual(miss_code, 2)

    def test_validate_and_list_commands(self) -> None:
        val_buf = io.StringIO()
        with redirect_stdout(val_buf):
            code = main(["validate", "--rules", self.rules_dir, "--schema", self.schema_path])
        self.assertEqual(code, 0)
        self.assertIn("Validated", val_buf.getvalue())

        list_buf = io.StringIO()
        with redirect_stdout(list_buf):
            list_code = main(["list", "--rules", self.rules_dir])
        self.assertEqual(list_code, 0)
        self.assertIn("git-detached-head", list_buf.getvalue())


if __name__ == "__main__":
    unittest.main()

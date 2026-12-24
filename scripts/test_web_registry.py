"""Unit tests for web/app.js DOM rendering and web/rules.json integrity."""

import json
import os
import unittest


class TestWebRegistry(unittest.TestCase):
    def test_app_js_uses_safe_text_dom_apis(self) -> None:
        app_path = os.path.join("web", "app.js")
        with open(app_path, "r", encoding="utf-8") as fh:
            source = fh.read()
        self.assertIn("textContent", source)
        self.assertIn("replaceChildren", source)
        self.assertIn("createTextNodeElement", source)

    def test_rules_json_is_valid_and_populated(self) -> None:
        rules_path = os.path.join("web", "rules.json")
        with open(rules_path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        self.assertIsInstance(data, list)
        self.assertGreaterEqual(len(data), 3)
        for entry in data:
            self.assertIn("id", entry)
            self.assertIn("metadata", entry)
            self.assertIn("diagnosis", entry)


if __name__ == "__main__":
    unittest.main()

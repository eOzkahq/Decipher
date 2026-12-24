"""Unit tests for web/app.js DOM safety and web/rules.json integrity."""

import json
import os
import unittest


class TestWebRegistry(unittest.TestCase):
    def test_no_unsafe_dom_apis_in_app_js(self) -> None:
        app_path = os.path.join("web", "app.js")
        with open(app_path, "r", encoding="utf-8") as fh:
            source = fh.read()
        self.assertNotIn("innerHTML", source)
        self.assertNotIn("outerHTML", source)
        self.assertNotIn("dangerouslySetInnerHTML", source)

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

import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import test from "node:test";
import { loadRules } from "../src/loader.ts";
import { DecipherTS, matchRules } from "../src/matcher.ts";
import type { Rule } from "../src/types.ts";

test("all rules match their conformance fixtures", () => {
  const repoRoot = resolve(import.meta.dirname, "../..");
  const rules = loadRules(resolve(repoRoot, "rules"));
  assert.ok(rules.length >= 3);

  for (const rule of rules) {
    assert.ok(rule.tests.fixtures.length > 0, `Rule ${rule.id} missing fixtures`);
    for (const rel of rule.tests.fixtures) {
      const content = readFileSync(resolve(repoRoot, rel), "utf8");
      const matched = matchRules([rule], content);
      assert.equal(matched.length, 1, `Rule ${rule.id} failed fixture ${rel}`);
    }
  }
});

test("DecipherTS.explain returns Diagnosis or null", () => {
  const repoRoot = resolve(import.meta.dirname, "../..");
  const engine = new DecipherTS(resolve(repoRoot, "rules"));

  const diag = engine.explain("fatal: You are in 'detached HEAD' state");
  assert.ok(diag !== null);
  assert.equal(diag.rule_id, "git-detached-head");
  assert.equal(engine.explain("unknown error xyz123"), null);
});

test("exact strategy and platform filter", () => {
  const rule: Rule = {
    id: "exact-sample",
    metadata: { tool: "git", category: "test", version: "1.0.0", severity: "warning" },
    compatibility: { platforms: ["linux"] },
    match: { strategy: "exact", patterns: ["exact.literal"] },
    diagnosis: { title: "Exact", cause: "Cause" },
    fixes: [],
    tests: { fixtures: [] },
  };
  assert.equal(matchRules([rule], "hit exact.literal here", "linux").length, 1);
  assert.equal(matchRules([rule], "hit exactXliteral here", "linux").length, 0);
  assert.equal(matchRules([rule], "hit exact.literal here", "windows").length, 0);
});

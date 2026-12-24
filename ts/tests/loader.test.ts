import assert from "node:assert/strict";
import { resolve } from "node:path";
import test from "node:test";
import { loadRules } from "../src/loader.ts";
import { normalize } from "../src/normalizer.ts";

test("normalize strips ANSI sequences and CRLF", () => {
  const raw = "\x1b[31merror:\x1b[0m failed\r\nnext line\r\n  ";
  assert.equal(normalize(raw), "error: failed\nnext line");
});

test("loadRules loads repository YAML rules", () => {
  const rulesDir = resolve(import.meta.dirname, "../../rules");
  const rules = loadRules(rulesDir);
  assert.ok(rules.length >= 3);
  const ids = new Set(rules.map((r) => r.id));
  assert.ok(ids.has("git-detached-head"));
  assert.ok(ids.has("docker-port-already-allocated"));
});

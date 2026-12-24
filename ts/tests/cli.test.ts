import assert from "node:assert/strict";
import { resolve } from "node:path";
import test from "node:test";
import { runCli, VERSION } from "../src/cli.ts";

test("decipher-ts explain json and unknown exit code", () => {
  const rulesDir = resolve(import.meta.dirname, "../../rules");
  const out: string[] = [];
  const err: string[] = [];

  const code = runCli(
    ["explain", "--rules", rulesDir, "--format", "json", "You are in 'detached HEAD' state"],
    { stdout: (s) => out.push(s), stderr: (s) => err.push(s) },
  );
  assert.equal(code, 0);
  const parsed = JSON.parse(out.join("\n"));
  assert.equal(parsed[0].rule_id, "git-detached-head");

  const missOut: string[] = [];
  const missCode = runCli(
    ["explain", "--rules", rulesDir, "unknown xyz123"],
    { stdout: (s) => missOut.push(s), stderr: (s) => err.push(s) },
  );
  assert.equal(missCode, 2);
});

test("decipher-ts list and version", () => {
  const rulesDir = resolve(import.meta.dirname, "../../rules");
  const out: string[] = [];

  assert.equal(runCli(["version"], { stdout: (s) => out.push(s), stderr: () => {} }), 0);
  assert.ok(out[0].includes(VERSION));

  const listOut: string[] = [];
  assert.equal(
    runCli(["list", "--rules", rulesDir], { stdout: (s) => listOut.push(s), stderr: () => {} }),
    0,
  );
  assert.ok(listOut.some((l) => l.includes("git-detached-head")));
});

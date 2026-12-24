import { readdirSync, readFileSync, statSync } from "node:fs";
import { extname, join } from "node:path";
import type { Fix, MatchStrategy, Platform, RiskLevel, Rule } from "./types.ts";

function cleanScalar(raw: string): string {
  const s = raw.trim();
  if (
    s.length >= 2 &&
    ((s.startsWith('"') && s.endsWith('"')) || (s.startsWith("'") && s.endsWith("'")))
  ) {
    return s.slice(1, -1);
  }
  return s;
}

function splitKV(line: string): [string, string] | null {
  const idx = line.indexOf(":");
  if (idx <= 0) return null;
  return [line.slice(0, idx).trim(), cleanScalar(line.slice(idx + 1))];
}

/**
 * Parse a single YAML rule file matching schemas/rule.schema.json.
 */
export function parseRuleContent(raw: string, sourceFile = ""): Rule {
  const lines = raw.replace(/\r\n/g, "\n").split("\n");
  const rule: Rule = {
    id: "",
    metadata: { tool: "", category: "", version: "1.0.0", severity: "error" },
    compatibility: { platforms: [] },
    match: { strategy: "regex", patterns: [] },
    diagnosis: { title: "", cause: "" },
    fixes: [],
    references: [],
    tests: { fixtures: [] },
  };

  let section = "";
  let subSection = "";
  let inCauseBlock = false;
  let causeParts: string[] = [];
  let currentFix: Fix | null = null;
  let inFixCommands = false;

  const flushCause = () => {
    if (inCauseBlock) {
      rule.diagnosis.cause = causeParts.join(" ").trim();
      causeParts = [];
      inCauseBlock = false;
    }
  };
  const flushFix = () => {
    if (currentFix) {
      rule.fixes.push(currentFix);
      currentFix = null;
      inFixCommands = false;
    }
  };

  for (const rawLine of lines) {
    const trimmed = rawLine.trim();
    if (!trimmed || trimmed.startsWith("#")) continue;
    const indent = rawLine.length - rawLine.trimStart().length;

    if (indent === 0) {
      flushCause();
      flushFix();
      subSection = "";
      if (trimmed.startsWith("id:")) {
        rule.id = cleanScalar(trimmed.slice(3));
        section = "";
        continue;
      }
      section = trimmed.replace(/:$/, "");
      continue;
    }

    if (inCauseBlock && indent >= 4) {
      causeParts.push(trimmed);
      continue;
    }
    if (inCauseBlock && indent < 4) flushCause();

    if (section === "metadata") {
      const kv = splitKV(trimmed);
      if (kv) {
        const [k, v] = kv;
        if (k === "tool") rule.metadata.tool = v;
        if (k === "category") rule.metadata.category = v;
        if (k === "version") rule.metadata.version = v;
        if (k === "severity") rule.metadata.severity = v as Rule["metadata"]["severity"];
      }
    } else if (section === "compatibility") {
      if (trimmed.startsWith("platforms:")) subSection = "platforms";
      else if (subSection === "platforms" && trimmed.startsWith("- ")) {
        rule.compatibility.platforms.push(cleanScalar(trimmed.slice(2)) as Platform);
      }
    } else if (section === "match") {
      if (trimmed.startsWith("patterns:")) subSection = "patterns";
      else if (subSection === "patterns" && trimmed.startsWith("- ")) {
        rule.match.patterns.push(cleanScalar(trimmed.slice(2)));
      } else {
        const kv = splitKV(trimmed);
        if (kv && kv[0] === "strategy") rule.match.strategy = kv[1] as MatchStrategy;
      }
    } else if (section === "diagnosis") {
      const kv = splitKV(trimmed);
      if (kv) {
        const [k, v] = kv;
        if (k === "title") rule.diagnosis.title = v;
        if (k === "cause") {
          if (v === ">" || v === "|") inCauseBlock = true;
          else rule.diagnosis.cause = v;
        }
      }
    } else if (section === "fixes") {
      if (trimmed.startsWith("- ")) {
        flushFix();
        currentFix = { title: "", commands: [], risk: "safe" };
        const kv = splitKV(trimmed.slice(2));
        if (kv && kv[0] === "title") currentFix.title = kv[1];
        continue;
      }
      if (currentFix) {
        if (trimmed.startsWith("commands:")) {
          inFixCommands = true;
          continue;
        }
        if (inFixCommands && trimmed.startsWith("- ")) {
          currentFix.commands.push(cleanScalar(trimmed.slice(2)));
          continue;
        }
        inFixCommands = false;
        const kv = splitKV(trimmed);
        if (kv) {
          if (kv[0] === "title") currentFix.title = kv[1];
          if (kv[0] === "category") currentFix.category = kv[1] as Fix["category"];
          if (kv[0] === "risk") currentFix.risk = kv[1] as RiskLevel;
        }
      }
    } else if (section === "references" && trimmed.startsWith("- ")) {
      rule.references?.push(cleanScalar(trimmed.slice(2)));
    } else if (section === "tests") {
      if (trimmed.startsWith("fixtures:")) subSection = "fixtures";
      else if (subSection === "fixtures" && trimmed.startsWith("- ")) {
        rule.tests.fixtures.push(cleanScalar(trimmed.slice(2)));
      }
    }
  }
  flushCause();
  flushFix();

  if (!rule.id || rule.match.patterns.length === 0) {
    throw new Error(`Invalid rule ${sourceFile}: missing id or match.patterns`);
  }
  return rule;
}

function walkYaml(dir: string, out: string[] = []): string[] {
  for (const entry of readdirSync(dir)) {
    const full = join(dir, entry);
    if (statSync(full).isDirectory()) walkYaml(full, out);
    else if ([".yaml", ".yml"].includes(extname(entry).toLowerCase())) out.push(full);
  }
  return out;
}

/**
 * Recursively load and sort all YAML rules under rulesDir.
 */
export function loadRules(rulesDir: string): Rule[] {
  const files = walkYaml(rulesDir).sort();
  const rules = files.map((f) => parseRuleContent(readFileSync(f, "utf8"), f));
  return rules.sort((a, b) => a.id.localeCompare(b.id));
}

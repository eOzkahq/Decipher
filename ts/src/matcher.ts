import { loadRules } from "./loader.ts";
import { normalize } from "./normalizer.ts";
import type { Fix, Platform, Rule } from "./types.ts";

export interface Diagnosis {
  rule_id: string;
  tool: string;
  title: string;
  cause: string;
  fixes: Fix[];
  references: string[];
}

function ruleMatches(rule: Rule, normalizedInput: string): boolean {
  const strategy = rule.match.strategy ?? "regex";
  if (strategy === "exact") {
    return rule.match.patterns.some((p) => normalizedInput.includes(p));
  }
  return rule.match.patterns.some((p) => new RegExp(p).test(normalizedInput));
}

/**
 * Return all rules matching the normalized input, optionally filtered by platform.
 */
export function matchRules(rules: Rule[], rawInput: string, platform?: Platform): Rule[] {
  const normalized = normalize(rawInput);
  if (!normalized) return [];

  return rules.filter((rule) => {
    if (platform && rule.compatibility.platforms.length > 0) {
      if (!rule.compatibility.platforms.includes(platform)) return false;
    }
    return ruleMatches(rule, normalized);
  });
}

/**
 * Convert a matched Rule into a canonical Diagnosis object.
 */
export function toDiagnosis(rule: Rule): Diagnosis {
  return {
    rule_id: rule.id,
    tool: rule.metadata.tool,
    title: rule.diagnosis.title,
    cause: rule.diagnosis.cause,
    fixes: rule.fixes,
    references: rule.references ?? [],
  };
}

/**
 * High-level TypeScript SDK entrypoint for offline error diagnosis.
 */
export class DecipherTS {
  readonly rules: Rule[];

  constructor(rulesDir = "rules") {
    this.rules = loadRules(rulesDir);
  }

  explainAll(rawInput: string, platform?: Platform): Diagnosis[] {
    return matchRules(this.rules, rawInput, platform).map(toDiagnosis);
  }

  explain(rawInput: string, platform?: Platform): Diagnosis | null {
    const all = this.explainAll(rawInput, platform);
    return all.length > 0 ? all[0] : null;
  }
}

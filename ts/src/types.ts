export type RiskLevel = "safe" | "low" | "moderate" | "high" | "critical";
export type Platform = "linux" | "windows" | "macos";
export type MatchStrategy = "exact" | "regex";

export interface Fix {
  title: string;
  category?: "recommended" | "alternative" | "workaround" | "advanced";
  commands: string[];
  risk: RiskLevel;
}

export interface Rule {
  id: string;
  metadata: {
    tool: string;
    category: string;
    version: string;
    severity: "info" | "warning" | "error" | "critical";
  };
  compatibility: {
    platforms: Platform[];
  };
  match: {
    strategy?: MatchStrategy;
    patterns: string[];
  };
  diagnosis: {
    title: string;
    explanation?: string;
    cause: string;
    details?: string;
  };
  fixes: Fix[];
  references?: string[];
  tests: {
    fixtures: string[];
  };
}

export interface TelemetryEvent {
  rule_id: string;
  tool: string;
  os: Platform;
}

import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { loadRules } from "./loader.ts";
import { DecipherTS } from "./matcher.ts";

export const VERSION = "0.1.0-alpha";

export interface CliIO {
  stdout: (line: string) => void;
  stderr: (line: string) => void;
}

const defaultIO: CliIO = {
  stdout: (line) => console.log(line),
  stderr: (line) => console.error(line),
};

/**
 * Execute the decipher-ts CLI and return a process exit code.
 */
export function runCli(argv: string[], io: CliIO = defaultIO): number {
  const [cmd, ...rest] = argv;
  if (!cmd || cmd === "help" || cmd === "--help" || cmd === "-h") {
    io.stdout("Usage: decipher-ts <explain|list|version> [options]");
    return cmd ? 0 : 1;
  }

  if (cmd === "version" || cmd === "--version" || cmd === "-v") {
    io.stdout(`decipher-ts ${VERSION}`);
    return 0;
  }

  let rulesDir = "rules";
  let filePath = "";
  let format = "text";
  const textParts: string[] = [];

  for (let i = 0; i < rest.length; i++) {
    const arg = rest[i];
    if (arg === "--rules" && rest[i + 1]) {
      rulesDir = rest[++i];
    } else if (arg === "--file" && rest[i + 1]) {
      filePath = rest[++i];
    } else if (arg === "--format" && rest[i + 1]) {
      format = rest[++i];
    } else {
      textParts.push(arg);
    }
  }

  if (cmd === "list") {
    for (const rule of loadRules(rulesDir)) {
      io.stdout(`${rule.id.padEnd(32)} [${rule.metadata.tool}] ${rule.diagnosis.title}`);
    }
    return 0;
  }

  if (cmd === "explain" || cmd === "diagnose") {
    const input = filePath ? readFileSync(filePath, "utf8") : textParts.join(" ");
    if (!input.trim()) {
      io.stderr("no error input provided (pass text or --file)");
      return 1;
    }

    const engine = new DecipherTS(rulesDir);
    const matches = engine.explainAll(input);

    if (format === "json") {
      io.stdout(JSON.stringify(matches, null, 2));
      return matches.length > 0 ? 0 : 2;
    }

    if (matches.length === 0) {
      io.stdout("No matching rule found in local registry.");
      return 2;
    }

    matches.forEach((diag, idx) => {
      if (idx > 0) io.stdout("\n---");
      io.stdout(`[${diag.tool}] ${diag.title} (${diag.rule_id})`);
      io.stdout(`Cause: ${diag.cause}`);
      if (diag.fixes.length > 0) {
        io.stdout("Recommended Fixes:");
        for (const fix of diag.fixes) {
          io.stdout(`  - ${fix.title} [risk: ${fix.risk}]`);
          for (const c of fix.commands) io.stdout(`      $ ${c}`);
        }
      }
    });
    return 0;
  }

  io.stderr(`unknown command: ${cmd}`);
  return 1;
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  process.exitCode = runCli(process.argv.slice(2));
}

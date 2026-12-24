mod matcher;
mod normalizer;
mod rule;

use std::env;
use std::fs;
use std::path::Path;
use std::process;

use matcher::{match_rules, to_diagnosis, Diagnosis};
use rule::load_rules;

const VERSION: &str = "0.1.0-alpha";

fn escape_json(s: &str) -> String {
    s.replace('\\', "\\\\")
        .replace('"', "\\\"")
        .replace('\n', "\\n")
        .replace('\r', "\\r")
}

fn format_diagnoses_json(diags: &[Diagnosis]) -> String {
    let items: Vec<String> = diags
        .iter()
        .map(|d| {
            format!(
                "  {{\"rule_id\":\"{}\",\"tool\":\"{}\",\"title\":\"{}\",\"cause\":\"{}\"}}",
                escape_json(&d.rule_id),
                escape_json(&d.tool),
                escape_json(&d.title),
                escape_json(&d.cause)
            )
        })
        .collect();
    format!("[\n{}\n]", items.join(",\n"))
}

pub fn run_cli(args: &[String]) -> (i32, String, String) {
    let Some(cmd) = args.first().map(String::as_str) else {
        return (
            1,
            String::from("Usage: decipher-rs <explain|list|version> [options]"),
            String::new(),
        );
    };

    if cmd == "version" || cmd == "--version" || cmd == "-v" {
        return (0, format!("decipher-rs {VERSION}"), String::new());
    }
    if cmd == "help" || cmd == "--help" || cmd == "-h" {
        return (
            0,
            String::from("Usage: decipher-rs <explain|list|version> [options]"),
            String::new(),
        );
    }

    let mut rules_dir = String::from("rules");
    let mut file_path = String::new();
    let mut format = String::from("text");
    let mut text_parts: Vec<String> = Vec::new();

    let mut idx = 1;
    while idx < args.len() {
        match args[idx].as_str() {
            "--rules" if idx + 1 < args.len() => {
                idx += 1;
                rules_dir = args[idx].clone();
            }
            "--file" if idx + 1 < args.len() => {
                idx += 1;
                file_path = args[idx].clone();
            }
            "--format" if idx + 1 < args.len() => {
                idx += 1;
                format = args[idx].clone();
            }
            other => text_parts.push(other.to_string()),
        }
        idx += 1;
    }

    let rules = match load_rules(Path::new(&rules_dir)) {
        Ok(r) => r,
        Err(e) => return (1, String::new(), format!("error loading rules: {e}")),
    };

    if cmd == "list" {
        let out = rules
            .iter()
            .map(|r| format!("{:<32} [{}] {}", r.id, r.tool, r.title))
            .collect::<Vec<_>>()
            .join("\n");
        return (0, out, String::new());
    }

    if cmd == "explain" || cmd == "diagnose" {
        let input = if !file_path.is_empty() {
            match fs::read_to_string(&file_path) {
                Ok(c) => c,
                Err(e) => return (1, String::new(), format!("error reading file: {e}")),
            }
        } else {
            text_parts.join(" ")
        };

        if input.trim().is_empty() {
            return (
                1,
                String::new(),
                String::from("no error input provided (pass text or --file)"),
            );
        }

        let matched = match_rules(&rules, &input, None);
        let diags: Vec<Diagnosis> = matched.into_iter().map(to_diagnosis).collect();

        if format == "json" {
            let code = if diags.is_empty() { 2 } else { 0 };
            return (code, format_diagnoses_json(&diags), String::new());
        }

        if diags.is_empty() {
            return (
                2,
                String::from("No matching rule found in local registry."),
                String::new(),
            );
        }

        let mut lines = Vec::new();
        for (i, d) in diags.iter().enumerate() {
            if i > 0 {
                lines.push(String::from("\n---"));
            }
            lines.push(format!("[{}] {} ({})", d.tool, d.title, d.rule_id));
            lines.push(format!("Cause: {}", d.cause));
            if !d.fixes.is_empty() {
                lines.push(String::from("Recommended Fixes:"));
                for f in &d.fixes {
                    lines.push(format!("  - {} [risk: {}]", f.title, f.risk));
                    for c in &f.commands {
                        lines.push(format!("      $ {c}"));
                    }
                }
            }
        }
        return (0, lines.join("\n"), String::new());
    }

    (1, String::new(), format!("unknown command: {cmd}"))
}

fn main() {
    let args: Vec<String> = env::args().skip(1).collect();
    let (code, out, err) = run_cli(&args);
    if !out.is_empty() {
        println!("{out}");
    }
    if !err.is_empty() {
        eprintln!("{err}");
    }
    process::exit(code);
}

#[cfg(test)]
mod tests {
    use super::{run_cli, VERSION};
    use std::path::Path;

    #[test]
    fn cli_explain_json_and_unknown_exit_code() {
        let rules = Path::new(env!("CARGO_MANIFEST_DIR")).join("..").join("rules");
        let rules_str = rules.to_string_lossy().to_string();

        let (code, out, _) = run_cli(&[
            "explain".into(),
            "--rules".into(),
            rules_str.clone(),
            "--format".into(),
            "json".into(),
            "You are in 'detached HEAD' state".into(),
        ]);
        assert_eq!(code, 0);
        assert!(out.contains("git-detached-head"));

        let (miss_code, _, _) = run_cli(&[
            "explain".into(),
            "--rules".into(),
            rules_str,
            "unknown xyz123".into(),
        ]);
        assert_eq!(miss_code, 2);
    }

    #[test]
    fn cli_list_and_version() {
        let rules = Path::new(env!("CARGO_MANIFEST_DIR")).join("..").join("rules");
        let (vcode, vout, _) = run_cli(&["version".into()]);
        assert_eq!(vcode, 0);
        assert!(vout.contains(VERSION));

        let (lcode, lout, _) = run_cli(&[
            "list".into(),
            "--rules".into(),
            rules.to_string_lossy().to_string(),
        ]);
        assert_eq!(lcode, 0);
        assert!(lout.contains("git-detached-head"));
    }
}

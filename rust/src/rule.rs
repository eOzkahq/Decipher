use std::fs;
use std::path::{Path, PathBuf};

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Fix {
    pub title: String,
    pub category: String,
    pub commands: Vec<String>,
    pub risk: String,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Rule {
    pub id: String,
    pub tool: String,
    pub category: String,
    pub severity: String,
    pub title: String,
    pub cause: String,
    pub strategy: String,
    pub patterns: Vec<String>,
    pub platforms: Vec<String>,
    pub fixes: Vec<Fix>,
    pub references: Vec<String>,
    pub fixtures: Vec<String>,
    pub source_file: String,
}

fn clean_scalar(raw: &str) -> String {
    let s = raw.trim();
    if s.len() >= 2
        && ((s.starts_with('"') && s.ends_with('"'))
            || (s.starts_with('\'') && s.ends_with('\'')))
    {
        return s[1..s.len() - 1].to_string();
    }
    s.to_string()
}

fn split_kv(line: &str) -> Option<(String, String)> {
    let idx = line.find(':')?;
    if idx == 0 {
        return None;
    }
    Some((
        line[..idx].trim().to_string(),
        clean_scalar(&line[idx + 1..]),
    ))
}

/// Parse a single YAML rule file matching schemas/rule.schema.json.
pub fn parse_rule_str(raw: &str, source_file: &str) -> Result<Rule, String> {
    let mut rule = Rule {
        id: String::new(),
        tool: String::new(),
        category: String::new(),
        severity: String::from("error"),
        title: String::new(),
        cause: String::new(),
        strategy: String::from("regex"),
        patterns: Vec::new(),
        platforms: Vec::new(),
        fixes: Vec::new(),
        references: Vec::new(),
        fixtures: Vec::new(),
        source_file: source_file.to_string(),
    };

    let mut section = String::new();
    let mut sub_section = String::new();
    let mut in_cause_block = false;
    let mut cause_parts: Vec<String> = Vec::new();
    let mut current_fix: Option<Fix> = None;
    let mut in_fix_commands = false;

    for raw_line in raw.replace("\r\n", "\n").lines() {
        let trimmed = raw_line.trim();
        if trimmed.is_empty() || trimmed.starts_with('#') {
            continue;
        }
        let indent = raw_line.len() - raw_line.trim_start().len();

        if indent == 0 {
            if in_cause_block {
                rule.cause = cause_parts.join(" ").trim().to_string();
                cause_parts.clear();
                in_cause_block = false;
            }
            if let Some(fix) = current_fix.take() {
                rule.fixes.push(fix);
                in_fix_commands = false;
            }
            sub_section.clear();
            if let Some(rest) = trimmed.strip_prefix("id:") {
                rule.id = clean_scalar(rest);
                section.clear();
                continue;
            }
            section = trimmed.trim_end_matches(':').to_string();
            continue;
        }

        if in_cause_block && indent >= 4 {
            cause_parts.push(trimmed.to_string());
            continue;
        }
        if in_cause_block && indent < 4 {
            rule.cause = cause_parts.join(" ").trim().to_string();
            cause_parts.clear();
            in_cause_block = false;
        }

        match section.as_str() {
            "metadata" => {
                if let Some((k, v)) = split_kv(trimmed) {
                    match k.as_str() {
                        "tool" => rule.tool = v,
                        "category" => rule.category = v,
                        "severity" => rule.severity = v,
                        _ => {}
                    }
                }
            }
            "compatibility" => {
                if trimmed.starts_with("platforms:") {
                    sub_section = String::from("platforms");
                } else if sub_section == "platforms" {
                    if let Some(item) = trimmed.strip_prefix("- ") {
                        rule.platforms.push(clean_scalar(item));
                    }
                }
            }
            "match" => {
                if trimmed.starts_with("patterns:") {
                    sub_section = String::from("patterns");
                } else if sub_section == "patterns" {
                    if let Some(item) = trimmed.strip_prefix("- ") {
                        rule.patterns.push(clean_scalar(item));
                    }
                } else if let Some((k, v)) = split_kv(trimmed) {
                    if k == "strategy" {
                        rule.strategy = v;
                    }
                }
            }
            "diagnosis" => {
                if let Some((k, v)) = split_kv(trimmed) {
                    if k == "title" {
                        rule.title = v;
                    } else if k == "cause" {
                        if v == ">" || v == "|" {
                            in_cause_block = true;
                        } else {
                            rule.cause = v;
                        }
                    }
                }
            }
            "fixes" => {
                if let Some(rest) = trimmed.strip_prefix("- ") {
                    if let Some(fix) = current_fix.take() {
                        rule.fixes.push(fix);
                    }
                    in_fix_commands = false;
                    let mut fix = Fix {
                        title: String::new(),
                        category: String::from("recommended"),
                        commands: Vec::new(),
                        risk: String::from("safe"),
                    };
                    if let Some((k, v)) = split_kv(rest) {
                        if k == "title" {
                            fix.title = v;
                        }
                    }
                    current_fix = Some(fix);
                    continue;
                }
                if let Some(fix) = current_fix.as_mut() {
                    if trimmed.starts_with("commands:") {
                        in_fix_commands = true;
                        continue;
                    }
                    if in_fix_commands {
                        if let Some(cmd) = trimmed.strip_prefix("- ") {
                            fix.commands.push(clean_scalar(cmd));
                            continue;
                        }
                        in_fix_commands = false;
                    }
                    if let Some((k, v)) = split_kv(trimmed) {
                        match k.as_str() {
                            "title" => fix.title = v,
                            "category" => fix.category = v,
                            "risk" => fix.risk = v,
                            _ => {}
                        }
                    }
                }
            }
            "references" => {
                if let Some(item) = trimmed.strip_prefix("- ") {
                    rule.references.push(clean_scalar(item));
                }
            }
            "tests" => {
                if trimmed.starts_with("fixtures:") {
                    sub_section = String::from("fixtures");
                } else if sub_section == "fixtures" {
                    if let Some(item) = trimmed.strip_prefix("- ") {
                        rule.fixtures.push(clean_scalar(item));
                    }
                }
            }
            _ => {}
        }
    }

    if in_cause_block {
        rule.cause = cause_parts.join(" ").trim().to_string();
    }
    if let Some(fix) = current_fix.take() {
        rule.fixes.push(fix);
    }

    if rule.id.is_empty() || rule.patterns.is_empty() {
        return Err(format!("invalid rule {source_file}: missing id or patterns"));
    }
    Ok(rule)
}

fn collect_yaml_files(dir: &Path, out: &mut Vec<PathBuf>) -> Result<(), String> {
    let entries = fs::read_dir(dir).map_err(|e| format!("read_dir {}: {e}", dir.display()))?;
    for entry in entries {
        let path = entry.map_err(|e| e.to_string())?.path();
        if path.is_dir() {
            collect_yaml_files(&path, out)?;
        } else if let Some(ext) = path.extension().and_then(|s| s.to_str()) {
            if ext.eq_ignore_ascii_case("yaml") || ext.eq_ignore_ascii_case("yml") {
                out.push(path);
            }
        }
    }
    Ok(())
}

/// Recursively load and sort all YAML rules under rules_dir.
pub fn load_rules(rules_dir: &Path) -> Result<Vec<Rule>, String> {
    let mut paths = Vec::new();
    collect_yaml_files(rules_dir, &mut paths)?;
    paths.sort();

    let mut rules = Vec::with_capacity(paths.len());
    for path in paths {
        let raw = fs::read_to_string(&path).map_err(|e| format!("read {}: {e}", path.display()))?;
        rules.push(parse_rule_str(&raw, &path.to_string_lossy())?);
    }
    rules.sort_by(|a, b| a.id.cmp(&b.id));
    Ok(rules)
}

#[cfg(test)]
mod tests {
    use super::load_rules;
    use std::path::Path;

    #[test]
    fn loads_repository_rules() {
        let rules_dir = Path::new(env!("CARGO_MANIFEST_DIR")).join("..").join("rules");
        let rules = load_rules(&rules_dir).expect("load_rules should succeed");
        assert!(rules.len() >= 3);
        assert!(rules.iter().any(|r| r.id == "git-detached-head"));
        assert!(rules.iter().any(|r| r.id == "docker-port-already-allocated"));
    }
}

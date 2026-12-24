use crate::normalizer::normalize;
use crate::rule::{Fix, Rule};

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Diagnosis {
    pub rule_id: String,
    pub tool: String,
    pub title: String,
    pub cause: String,
    pub fixes: Vec<Fix>,
    pub references: Vec<String>,
}

fn pattern_matches(pattern: &str, text: &str, exact: bool) -> bool {
    if exact || !pattern.contains(".*") {
        return text.contains(pattern);
    }
    let parts: Vec<&str> = pattern.split(".*").collect();
    for line in text.lines() {
        let mut rest = line;
        let mut all_found = true;
        for part in &parts {
            if part.is_empty() {
                continue;
            }
            if let Some(pos) = rest.find(part) {
                rest = &rest[pos + part.len()..];
            } else {
                all_found = false;
                break;
            }
        }
        if all_found {
            return true;
        }
    }
    false
}

/// Return all rules matching the normalized input, optionally filtered by platform.
pub fn match_rules<'a>(
    rules: &'a [Rule],
    raw_input: &str,
    platform: Option<&str>,
) -> Vec<&'a Rule> {
    let normalized = normalize(raw_input);
    if normalized.is_empty() {
        return Vec::new();
    }

    rules
        .iter()
        .filter(|rule| {
            if let Some(plat) = platform {
                if !rule.platforms.is_empty() && !rule.platforms.iter().any(|p| p == plat) {
                    return false;
                }
            }
            let exact = rule.strategy == "exact";
            rule.patterns
                .iter()
                .any(|p| pattern_matches(p, &normalized, exact))
        })
        .collect()
}

/// Convert a matched Rule into a Diagnosis struct.
pub fn to_diagnosis(rule: &Rule) -> Diagnosis {
    Diagnosis {
        rule_id: rule.id.clone(),
        tool: rule.tool.clone(),
        title: rule.title.clone(),
        cause: rule.cause.clone(),
        fixes: rule.fixes.clone(),
        references: rule.references.clone(),
    }
}

#[cfg(test)]
mod tests {
    use super::{match_rules, to_diagnosis};
    use crate::rule::{load_rules, Rule};
    use std::fs;
    use std::path::Path;

    #[test]
    fn all_rules_match_their_fixtures() {
        let root = Path::new(env!("CARGO_MANIFEST_DIR")).join("..");
        let rules = load_rules(&root.join("rules")).expect("load_rules should succeed");
        assert!(rules.len() >= 3);

        for rule in &rules {
            assert!(!rule.fixtures.is_empty(), "rule {} missing fixtures", rule.id);
            for fx in &rule.fixtures {
                let content = fs::read_to_string(root.join(fx)).expect("fixture should be readable");
                let matched = match_rules(std::slice::from_ref(rule), &content, None);
                assert_eq!(matched.len(), 1, "rule {} failed fixture {}", rule.id, fx);
            }
        }
    }

    #[test]
    fn exact_strategy_and_platform_filter() {
        let rule = Rule {
            id: String::from("exact-sample"),
            tool: String::from("git"),
            category: String::from("test"),
            severity: String::from("warning"),
            title: String::from("Exact"),
            cause: String::from("Cause"),
            strategy: String::from("exact"),
            patterns: vec![String::from("a.*b")],
            platforms: vec![String::from("linux")],
            fixes: Vec::new(),
            references: Vec::new(),
            fixtures: Vec::new(),
            source_file: String::new(),
        };

        assert_eq!(match_rules(std::slice::from_ref(&rule), "literal a.*b", Some("linux")).len(), 1);
        assert_eq!(match_rules(std::slice::from_ref(&rule), "literal aXXb", Some("linux")).len(), 0);
        assert_eq!(match_rules(std::slice::from_ref(&rule), "literal a.*b", Some("windows")).len(), 0);
        assert_eq!(to_diagnosis(&rule).rule_id, "exact-sample");
    }
}

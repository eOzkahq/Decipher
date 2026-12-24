package matcher

import (
	"fmt"
	"io/fs"
	"os"
	"path/filepath"
	"regexp"
	"sort"
	"strings"

	"github.com/eozkahq/decipher/internal/normalizer"
)

// Fix represents a single safety-classified remediation option.
type Fix struct {
	Title    string   `json:"title"`
	Category string   `json:"category,omitempty"`
	Commands []string `json:"commands"`
	Risk     string   `json:"risk"`
}

// Rule represents a parsed error signature definition from rules/<tool>/<id>.yaml.
type Rule struct {
	ID         string   `json:"id"`
	Tool       string   `json:"tool"`
	Category   string   `json:"category"`
	Severity   string   `json:"severity"`
	Title      string   `json:"title"`
	Cause      string   `json:"cause"`
	Patterns   []string `json:"patterns"`
	Fixes      []Fix    `json:"fixes"`
	References []string `json:"references,omitempty"`
	Fixtures   []string `json:"fixtures,omitempty"`
	SourceFile string   `json:"source_file"`

	compiled []*regexp.Regexp
}

// LoadRules walks rulesDir and parses all .yaml / .yml rule files.
func LoadRules(rulesDir string) ([]Rule, error) {
	var rules []Rule
	err := filepath.WalkDir(rulesDir, func(path string, d fs.DirEntry, walkErr error) error {
		if walkErr != nil {
			return walkErr
		}
		if d.IsDir() {
			return nil
		}
		ext := strings.ToLower(filepath.Ext(d.Name()))
		if ext != ".yaml" && ext != ".yml" {
			return nil
		}
		r, err := parseRuleFile(path)
		if err != nil {
			return fmt.Errorf("parse %s: %w", path, err)
		}
		rules = append(rules, r)
		return nil
	})
	if err != nil {
		return nil, err
	}
	sort.Slice(rules, func(i, j int) bool {
		return rules[i].ID < rules[j].ID
	})
	return rules, nil
}

// Match returns all rules whose patterns match the normalized input.
func Match(rules []Rule, rawInput string) []Rule {
	normalized := normalizer.Normalize(rawInput)
	if normalized == "" {
		return nil
	}
	var matched []Rule
	for _, r := range rules {
		for _, re := range r.compiled {
			if re.MatchString(normalized) {
				matched = append(matched, r)
				break
			}
		}
	}
	return matched
}

func parseRuleFile(path string) (Rule, error) {
	raw, err := os.ReadFile(path)
	if err != nil {
		return Rule{}, err
	}
	lines := strings.Split(strings.ReplaceAll(string(raw), "\r\n", "\n"), "\n")

	r := Rule{SourceFile: filepath.ToSlash(path)}
	section := ""
	subSection := ""
	inCauseBlock := false
	var causeParts []string
	var currentFix *Fix
	inFixCommands := false

	flushCause := func() {
		if inCauseBlock {
			r.Cause = strings.TrimSpace(strings.Join(causeParts, " "))
			causeParts = nil
			inCauseBlock = false
		}
	}
	flushFix := func() {
		if currentFix != nil {
			r.Fixes = append(r.Fixes, *currentFix)
			currentFix = nil
			inFixCommands = false
		}
	}

	for _, rawLine := range lines {
		trimmed := strings.TrimSpace(rawLine)
		if trimmed == "" || strings.HasPrefix(trimmed, "#") {
			continue
		}
		indent := len(rawLine) - len(strings.TrimLeft(rawLine, " "))

		if indent == 0 {
			flushCause()
			flushFix()
			subSection = ""
			if strings.HasPrefix(trimmed, "id:") {
				r.ID = cleanScalar(strings.TrimPrefix(trimmed, "id:"))
				section = ""
				continue
			}
			section = strings.TrimSuffix(trimmed, ":")
			continue
		}

		if inCauseBlock && indent >= 4 {
			causeParts = append(causeParts, trimmed)
			continue
		}
		if inCauseBlock && indent < 4 {
			flushCause()
		}

		switch section {
		case "metadata":
			if k, v, ok := splitKV(trimmed); ok {
				switch k {
				case "tool":
					r.Tool = v
				case "category":
					r.Category = v
				case "severity":
					r.Severity = v
				}
			}
		case "match":
			if strings.HasPrefix(trimmed, "patterns:") {
				subSection = "patterns"
			} else if subSection == "patterns" && strings.HasPrefix(trimmed, "- ") {
				r.Patterns = append(r.Patterns, cleanScalar(strings.TrimPrefix(trimmed, "- ")))
			}
		case "diagnosis":
			if k, v, ok := splitKV(trimmed); ok {
				switch k {
				case "title":
					r.Title = v
				case "cause":
					if v == ">" || v == "|" {
						inCauseBlock = true
					} else {
						r.Cause = v
					}
				}
			}
		case "fixes":
			if strings.HasPrefix(trimmed, "- ") {
				flushFix()
				currentFix = &Fix{}
				rest := strings.TrimSpace(strings.TrimPrefix(trimmed, "- "))
				if k, v, ok := splitKV(rest); ok && k == "title" {
					currentFix.Title = v
				}
				continue
			}
			if currentFix != nil {
				if strings.HasPrefix(trimmed, "commands:") {
					inFixCommands = true
					continue
				}
				if inFixCommands && strings.HasPrefix(trimmed, "- ") {
					currentFix.Commands = append(currentFix.Commands, cleanScalar(strings.TrimPrefix(trimmed, "- ")))
					continue
				}
				inFixCommands = false
				if k, v, ok := splitKV(trimmed); ok {
					switch k {
					case "title":
						currentFix.Title = v
					case "category":
						currentFix.Category = v
					case "risk":
						currentFix.Risk = v
					}
				}
			}
		case "references":
			if strings.HasPrefix(trimmed, "- ") {
				r.References = append(r.References, cleanScalar(strings.TrimPrefix(trimmed, "- ")))
			}
		case "tests":
			if strings.HasPrefix(trimmed, "fixtures:") {
				subSection = "fixtures"
			} else if subSection == "fixtures" && strings.HasPrefix(trimmed, "- ") {
				r.Fixtures = append(r.Fixtures, cleanScalar(strings.TrimPrefix(trimmed, "- ")))
			}
		}
	}
	flushCause()
	flushFix()

	if r.ID == "" || len(r.Patterns) == 0 {
		return Rule{}, fmt.Errorf("missing required id or match.patterns")
	}
	for _, p := range r.Patterns {
		re, err := regexp.Compile(p)
		if err != nil {
			return Rule{}, fmt.Errorf("invalid regex %q: %w", p, err)
		}
		r.compiled = append(r.compiled, re)
	}
	return r, nil
}

func splitKV(line string) (string, string, bool) {
	idx := strings.Index(line, ":")
	if idx <= 0 {
		return "", "", false
	}
	key := strings.TrimSpace(line[:idx])
	val := cleanScalar(line[idx+1:])
	return key, val, true
}

func cleanScalar(s string) string {
	s = strings.TrimSpace(s)
	if len(s) >= 2 {
		if (s[0] == '"' && s[len(s)-1] == '"') || (s[0] == '\'' && s[len(s)-1] == '\'') {
			return s[1 : len(s)-1]
		}
	}
	return s
}

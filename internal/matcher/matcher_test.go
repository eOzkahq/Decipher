package matcher

import (
	"os"
	"path/filepath"
	"testing"
)

func TestLoadRulesAndMatchFixtures(t *testing.T) {
	repoRoot := filepath.Join("..", "..")
	rulesDir := filepath.Join(repoRoot, "rules")

	rules, err := LoadRules(rulesDir)
	if err != nil {
		t.Fatalf("LoadRules failed: %v", err)
	}
	if len(rules) == 0 {
		t.Fatal("expected at least one rule in rules/")
	}

	for _, r := range rules {
		if len(r.Fixtures) == 0 {
			t.Errorf("rule %s has no fixtures", r.ID)
			continue
		}
		for _, fx := range r.Fixtures {
			data, err := os.ReadFile(filepath.Join(repoRoot, fx))
			if err != nil {
				t.Errorf("rule %s fixture %s read error: %v", r.ID, fx, err)
				continue
			}
			matches := Match([]Rule{r}, string(data))
			if len(matches) == 0 {
				t.Errorf("rule %s did not match its own fixture %s", r.ID, fx)
			}
		}
	}
}

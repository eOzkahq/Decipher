package normalizer

import (
	"regexp"
	"strings"
)

var ansiPattern = regexp.MustCompile(`\x1b\[[0-9;]*[a-zA-Z]`)

// Normalize cleans terminal output for consistent rule matching while
// preserving meaningful technical tokens.
func Normalize(input string) string {
	cleaned := ansiPattern.ReplaceAllString(input, "")
	cleaned = strings.ReplaceAll(cleaned, "\r\n", "\n")
	cleaned = strings.ReplaceAll(cleaned, "\r", "\n")
	return strings.TrimSpace(cleaned)
}

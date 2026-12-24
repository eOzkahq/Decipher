package main

import (
	"encoding/json"
	"flag"
	"fmt"
	"io"
	"os"
	"strings"

	"github.com/eozkahq/decipher/internal/matcher"
)

const version = "0.1.0-alpha"

func main() {
	if len(os.Args) < 2 {
		printUsage()
		os.Exit(1)
	}

	cmd := os.Args[1]
	switch cmd {
	case "version", "--version", "-v":
		fmt.Printf("decipher %s\n", version)
	case "list":
		runList(os.Args[2:])
	case "explain", "diagnose":
		runExplain(os.Args[2:])
	case "help", "--help", "-h":
		printUsage()
	default:
		// Treat bare arguments as direct error text for quick CLI ergonomics.
		runExplain(os.Args[1:])
	}
}

func runList(args []string) {
	fs := flag.NewFlagSet("list", flag.ExitOnError)
	rulesDir := fs.String("rules", "rules", "Path to rules directory")
	_ = fs.Parse(args)

	rules, err := matcher.LoadRules(*rulesDir)
	if err != nil {
		fmt.Fprintf(os.Stderr, "error loading rules: %v\n", err)
		os.Exit(1)
	}
	for _, r := range rules {
		fmt.Printf("%-32s [%s] %s\n", r.ID, r.Tool, r.Title)
	}
}

func runExplain(args []string) {
	fs := flag.NewFlagSet("explain", flag.ExitOnError)
	filePath := fs.String("file", "", "Path to error log file")
	rulesDir := fs.String("rules", "rules", "Path to rules directory")
	format := fs.String("format", "text", "Output format: text or json")
	_ = fs.Parse(args)

	var input string
	switch {
	case *filePath != "":
		data, err := os.ReadFile(*filePath)
		if err != nil {
			fmt.Fprintf(os.Stderr, "error reading file: %v\n", err)
			os.Exit(1)
		}
		input = string(data)
	case fs.NArg() > 0:
		input = strings.Join(fs.Args(), " ")
	default:
		stat, _ := os.Stdin.Stat()
		if (stat.Mode() & os.ModeCharDevice) == 0 {
			data, err := io.ReadAll(os.Stdin)
			if err != nil {
				fmt.Fprintf(os.Stderr, "error reading stdin: %v\n", err)
				os.Exit(1)
			}
			input = string(data)
		}
	}

	if strings.TrimSpace(input) == "" {
		fmt.Fprintln(os.Stderr, "no error input provided (pass text, --file, or pipe via stdin)")
		os.Exit(1)
	}

	rules, err := matcher.LoadRules(*rulesDir)
	if err != nil {
		fmt.Fprintf(os.Stderr, "error loading rules: %v\n", err)
		os.Exit(1)
	}

	matches := matcher.Match(rules, input)
	if *format == "json" {
		enc := json.NewEncoder(os.Stdout)
		enc.SetIndent("", "  ")
		_ = enc.Encode(matches)
		return
	}

	if len(matches) == 0 {
		fmt.Println("No matching rule found in local registry.")
		fmt.Println("Tip: Contribute a rule at https://github.com/eOzkahq/Decipher/issues/new/choose")
		os.Exit(2)
	}

	for i, m := range matches {
		if i > 0 {
			fmt.Println("\n---")
		}
		fmt.Printf("[%s] %s (%s)\n", m.Tool, m.Title, m.ID)
		fmt.Printf("Cause: %s\n", m.Cause)
		if len(m.Fixes) > 0 {
			fmt.Println("Recommended Fixes:")
			for _, f := range m.Fixes {
				fmt.Printf("  - %s [risk: %s]\n", f.Title, f.Risk)
				for _, c := range f.Commands {
					fmt.Printf("      $ %s\n", c)
				}
			}
		}
		if len(m.References) > 0 {
			fmt.Printf("Docs: %s\n", strings.Join(m.References, ", "))
		}
	}
}

func printUsage() {
	fmt.Println(`Decipher — Universal CLI / Shell Error Explainer & Fixer Registry

Usage:
  decipher explain "<error text>"
  decipher explain --file error.log [--format json]
  <command> 2>&1 | decipher explain
  decipher list [--rules rules]
  decipher version`)
}

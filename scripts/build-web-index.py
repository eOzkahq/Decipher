"""Build web/rules.json from rules/**/*.yaml for the static Web Registry Explorer."""

import glob
import json
import os
import yaml


def main() -> None:
    rule_files = sorted(
        glob.glob("rules/**/*.yaml", recursive=True)
        + glob.glob("rules/**/*.yml", recursive=True)
    )
    rules = []
    for path in rule_files:
        with open(path, "r", encoding="utf-8") as fh:
            data = yaml.safe_load(fh)
        data["source_file"] = path.replace("\\", "/")
        rules.append(data)

    os.makedirs("web", exist_ok=True)
    out_path = os.path.join("web", "rules.json")
    with open(out_path, "w", encoding="utf-8") as out:
        json.dump(rules, out, indent=2)
    print(f"Wrote {len(rules)} rule(s) to {out_path}")


if __name__ == "__main__":
    main()

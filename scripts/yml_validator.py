import sys
from pathlib import Path

import yaml


DEFAULT_FOLDER = Path(__file__).resolve().parent.parent / "detections"

REQUIRED_KEYS = {
    "name", "display_name", "description", "severity", "enabled", "query",
    "query_frequency", "query_period", "trigger_operator", "trigger_threshold", "tactics",
}
VALID_SEVERITIES = {"Informational", "Low", "Medium", "High"}


def validate(file):
    """Return a list of problems found in one rule file."""
    try:
        rule = yaml.safe_load(file.read_text())
    except yaml.YAMLError as e:
        return [f"invalid YAML: {e}"]

    if not isinstance(rule, dict):
        return ["file is empty or not a YAML mapping"]

    errors = []
    missing = REQUIRED_KEYS - rule.keys()
    if missing:
        errors.append(f"missing keys: {sorted(missing)}")
    if "severity" in rule and rule["severity"] not in VALID_SEVERITIES:
        errors.append(f"severity '{rule['severity']}' must be one of {sorted(VALID_SEVERITIES)}")
    if "tactics" in rule and not rule["tactics"]:
        errors.append("tactics must have at least one entry")
    return errors


def main():
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_FOLDER
    files = sorted(folder.glob("*.yml"))

    if not files:
        print(f"FAIL: no .yml files found in {folder}")
        sys.exit(1)

    failed = False
    for file in files:
        errors = validate(file)
        if errors:
            failed = True
            for error in errors:
                print(f"FAIL {file.name}: {error}")
        else:
            print(f"OK   {file.name}")

    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()

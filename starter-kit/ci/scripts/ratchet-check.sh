#!/usr/bin/env bash
# Monotonic Ratchet Checker ("Checks with a Memory")
# Enforces 3 non-negotiable rules:
#   1. Unknown is never green (missing baseline, bad JSON, or tool error exits non-zero).
#   2. current > baseline -> FAIL CI with exact file:line offenders.
#   3. current < baseline -> FAIL CI unless --shrink is passed (Shopify same-PR shrinkage rule).
set -euo pipefail

BASELINE=".ci/ratchet-baseline.json"
ROOT="."
SHRINK=0

usage() {
  cat <<'EOF'
Usage: ratchet-check.sh [--baseline <path>] [--root <dir>] [--shrink]

Options:
  --baseline <path>  Path to ratchet baseline JSON (default: .ci/ratchet-baseline.json)
  --root <dir>       Repository root directory to scan (default: .)
  --shrink           Update baseline JSON in place when offender counts decrease
  -h, --help         Show this help message
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --baseline)
      BASELINE="${2:?Missing value for --baseline}"
      shift 2
      ;;
    --root)
      ROOT="${2:?Missing value for --root}"
      shift 2
      ;;
    --shrink)
      SHRINK=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "ERROR: Unknown argument: $1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

if [[ ! -f "$BASELINE" ]]; then
  echo "ERROR: Baseline file not found: $BASELINE (unknown is never green)" >&2
  exit 2
fi

if [[ ! -d "$ROOT" ]]; then
  echo "ERROR: Root directory not found: $ROOT" >&2
  exit 2
fi

if ! command -v python3 >/dev/null 2>&1; then
  echo "ERROR: python3 is required to run ratchet-check.sh" >&2
  exit 2
fi

python3 - "$BASELINE" "$ROOT" "$SHRINK" <<'PY'
import json
import os
import re
import sys

baseline_path = sys.argv[1]
root_dir = os.path.abspath(sys.argv[2])
shrink_mode = sys.argv[3] == "1"

try:
    with open(baseline_path, "r", encoding="utf-8") as f:
        config = json.load(f)
except Exception as exc:
    print(f"ERROR: Failed to parse baseline JSON {baseline_path}: {exc}", file=sys.stderr)
    sys.exit(2)

rules = config.get("rules")
if not isinstance(rules, dict) or not rules:
    print("ERROR: Baseline JSON must define a non-empty 'rules' object.", file=sys.stderr)
    sys.exit(2)

exclude_dirs = set(config.get("exclude_dirs", [".git", "node_modules", "dist", "build"]))
baseline_abs = os.path.abspath(baseline_path)

all_files = []
for dirpath, dirnames, filenames in os.walk(root_dir):
    dirnames[:] = [d for d in dirnames if d not in exclude_dirs]
    for fname in filenames:
        fpath = os.path.join(dirpath, fname)
        if os.path.abspath(fpath) == baseline_abs:
            continue
        all_files.append(fpath)

failed = False
needs_shrink = []
updated = False

for rule_name, spec in rules.items():
    if not isinstance(spec, dict) or "pattern" not in spec or "max_count" not in spec:
        print(f"ERROR: Rule '{rule_name}' missing required 'pattern' or 'max_count'.", file=sys.stderr)
        sys.exit(2)

    try:
        regex = re.compile(spec["pattern"])
    except re.error as exc:
        print(f"ERROR: Invalid regex in rule '{rule_name}': {exc}", file=sys.stderr)
        sys.exit(2)

    exts = tuple(spec.get("file_extensions", []))
    max_count = int(spec["max_count"])
    matches = []

    for fpath in all_files:
        if exts and not fpath.endswith(exts):
            continue
        try:
            with open(fpath, "r", encoding="utf-8", errors="ignore") as fh:
                for lineno, line in enumerate(fh, start=1):
                    if regex.search(line):
                        rel = os.path.relpath(fpath, root_dir)
                        matches.append((rel, lineno, line.strip()[:120]))
        except OSError as exc:
            print(f"ERROR: Could not read {fpath}: {exc}", file=sys.stderr)
            sys.exit(2)

    count = len(matches)
    if count > max_count:
        failed = True
        print(f"[FAIL] {rule_name}: {count} offenders > baseline {max_count} (+{count - max_count})")
        for rel, lineno, snippet in matches[:20]:
            print(f"       {rel}:{lineno}: {snippet}")
        if len(matches) > 20:
            print(f"       ... and {len(matches) - 20} more")
    elif count < max_count:
        if shrink_mode:
            spec["max_count"] = count
            updated = True
            print(f"[SHRUNK] {rule_name}: {max_count} -> {count}")
        else:
            needs_shrink.append((rule_name, max_count, count))
            print(f"[SHRINK REQUIRED] {rule_name}: {count} offenders < baseline {max_count} (-{max_count - count})")
    else:
        print(f"[OK] {rule_name}: {count}/{max_count}")

if shrink_mode and updated:
    with open(baseline_path, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2)
        f.write("\n")
    print(f"Updated baseline written to {baseline_path}. Commit it in this PR.")

if failed:
    print("\nRatchet check FAILED: new legacy debt or guardrail suppressions were introduced.", file=sys.stderr)
    sys.exit(1)

if needs_shrink:
    print(
        f"\nRatchet check FAILED (same-PR shrinkage rule): You fixed legacy violations! "
        f"Run: ratchet-check.sh --shrink --baseline {baseline_path} --root {sys.argv[2]} "
        f"and commit the smaller baseline in this same PR.",
        file=sys.stderr,
    )
    sys.exit(1)

print("All monotonic ratchets passed.")
PY

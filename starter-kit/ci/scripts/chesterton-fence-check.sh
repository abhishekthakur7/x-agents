#!/usr/bin/env bash
# Chesterton's Fence Git-Archaeology Helper
# Outputs compact commit history (git log -S / git log -L + top commit context)
# before an agent removes or refactors strange legacy code.
set -euo pipefail

FILE=""
LINES=""
SYMBOL=""
LIMIT=5

usage() {
  cat <<'EOF'
Usage: chesterton-fence-check.sh [--file <path>] [--lines <start>,<end>] [--symbol <token>] [--limit <N>]

Examples:
  chesterton-fence-check.sh --symbol "legacy_fallback"
  chesterton-fence-check.sh --file src/orders/service.ts --lines 40,85
  chesterton-fence-check.sh --file src/orders/service.ts --lines 40,85 --symbol "qty <= 0" --limit 5
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --file)
      FILE="${2:?Missing value for --file}"
      shift 2
      ;;
    --lines)
      LINES="${2:?Missing value for --lines}"
      shift 2
      ;;
    --symbol)
      SYMBOL="${2:?Missing value for --symbol}"
      shift 2
      ;;
    --limit)
      LIMIT="${2:?Missing value for --limit}"
      shift 2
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

if [[ -z "$FILE" && -z "$SYMBOL" ]]; then
  echo "ERROR: Provide at least --file or --symbol." >&2
  usage >&2
  exit 2
fi

if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  echo "ERROR: Not inside a git repository." >&2
  exit 2
fi

SHAS=()

if [[ -n "$SYMBOL" ]]; then
  echo "=== Pickaxe History: git log -S \"$SYMBOL\" (max $LIMIT) ==="
  if [[ -n "$FILE" ]]; then
    git log -S "$SYMBOL" --oneline -n "$LIMIT" -- "$FILE" || true
    while IFS= read -r sha; do
      [[ -n "$sha" ]] && SHAS+=("$sha")
    done < <(git log -S "$SYMBOL" --format="%H" -n "$LIMIT" -- "$FILE" || true)
  else
    git log -S "$SYMBOL" --oneline -n "$LIMIT" || true
    while IFS= read -r sha; do
      [[ -n "$sha" ]] && SHAS+=("$sha")
    done < <(git log -S "$SYMBOL" --format="%H" -n "$LIMIT" || true)
  fi
  echo ""
fi

if [[ -n "$FILE" && -n "$LINES" ]]; then
  echo "=== Line-Range Evolution: git log -L $LINES:$FILE (max $LIMIT) ==="
  git log -L "$LINES:$FILE" -n "$LIMIT" --no-patch --format="%h %ad %an — %s" --date=short || true
  while IFS= read -r sha; do
    [[ -n "$sha" ]] && SHAS+=("$sha")
  done < <(git log -L "$LINES:$FILE" -n "$LIMIT" --no-patch --format="%H" || true)
  echo ""
elif [[ -n "$FILE" ]]; then
  echo "=== File History: git log -- $FILE (max $LIMIT) ==="
  git log --oneline -n "$LIMIT" -- "$FILE" || true
  while IFS= read -r sha; do
    [[ -n "$sha" ]] && SHAS+=("$sha")
  done < <(git log --format="%H" -n "$LIMIT" -- "$FILE" || true)
  echo ""
fi

if [[ ${#SHAS[@]} -eq 0 ]]; then
  echo "No matching commits found. If history is squashed/shallow, preserve behavior and escalate."
  exit 0
fi

echo "=== Top Introducing / Modifying Commit Rationales ==="
SEEN=""
COUNT=0
for sha in "${SHAS[@]}"; do
  if [[ "$SEEN" == *"$sha"* ]]; then
    continue
  fi
  SEEN="$SEEN $sha"
  COUNT=$((COUNT + 1))
  if [[ $COUNT -gt 3 ]]; then
    break
  fi
  git show --stat --format="---%nCommit: %H%nAuthor: %an <%ae>%nDate:   %ad%nTitle:  %s%n%n%b" --date=iso "$sha"
done

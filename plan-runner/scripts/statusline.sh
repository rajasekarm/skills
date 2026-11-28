#!/usr/bin/env bash
# Claude Code status line: show the plan-runner task that is In progress or In review.
# Reads docs/plans/*/plan.md under the repo root of the session's directory.
# Prints nothing when no task is active. Usage in settings.json:
#   "statusLine": {"type": "command", "command": "~/.claude/skills/plan-runner/scripts/statusline.sh"}
dir=$(jq -r '.workspace.current_dir // .cwd // empty' 2>/dev/null)
root=$(git -C "${dir:-.}" rev-parse --show-toplevel 2>/dev/null || echo "${dir:-.}")

for plan in "$root"/docs/plans/*/plan.md; do
  [ -f "$plan" ] || continue
  out=$(awk -v slug="$(basename "$(dirname "$plan")")" '
    /^## M[0-9]+:/ { m = substr($2, 1, length($2) - 1) }
    /^\| *T[0-9]+ *\|/ {
      # Hide pipes inside `code` or escaped as \| so they do not split cells.
      line = ""; q = 0
      for (i = 1; i <= length($0); i++) {
        c = substr($0, i, 1)
        if (c == "`") q = !q
        if (c == "\\" && substr($0, i + 1, 1) == "|") { line = line "\001"; i++; continue }
        line = line ((c == "|" && q) ? "\001" : c)
      }
      n = split(line, f, "|"); st = f[n-1]; gsub(/^ +| +$/, "", st)
      gsub(/\001/, "|", f[3])
      id = f[2]; gsub(/ /, "", id); total++
      if (st == "Done") done++
      if (!active && (st == "In progress" || st == "In review")) {
        d = f[3]; gsub(/^ +| +$/, "", d); if (length(d) > 50) d = substr(d, 1, 47) "..."
        active = m "/" id " " st ": " d
      }
    }
    END { if (active) printf "▶ %s · %s · %d/%d done", slug, active, done, total }
  ' "$plan")
  [ -n "$out" ] && { printf '%s' "$out"; exit 0; }
done
exit 0

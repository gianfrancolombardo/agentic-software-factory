#!/usr/bin/env bash
# Signs the tests by SHA (the gate of "Tests running"), with a cheap security check.
#
#   gate.sh run    --base origin/main --cmds .factory/gate.cmds --out openspec/changes/<id>/gate-report.md
#                  [--secrets auto|regex|off] [--audit auto|off] [--audit-cmd "<cmd>"]
#                  [--tier T0|T1|T2] [--sast-cmd "<cmd>"] [--mutation-cmd "<cmd>"]
#                  [--test-files ERE] [--source-files ERE]
#   gate.sh verify --report <path> | --change <id>   [--ignore openspec --ignore docs]
#
# run:    run every command in --cmds (one per line, stdin closed) on HEAD, which must
#         include the base. All commands run even if one fails. The script writes the
#         report, not the agent. Logs are not stored, so the report carries no log hash.
# verify: say whether the signature still covers HEAD: no application commits after the
#         signed SHA (openspec, specs and docs are ignored). --change finds the report in
#         openspec/changes/<id>/ or in openspec/changes/archive/<date>-<id>/.
# Security (run only):
#   secrets: lines added since the base. gitleaks if installed, else grep -E rules.
#            A line containing factory:allow-secret is ignored. A finding blocks (exit 3);
#            the value is never printed.
#   audit:   only when a dependency manifest changed. npm audit (high or critical count),
#            pip-audit (any vulnerability, it has no severity), or --audit-cmd (exit 0 none,
#            exit 1 high finding, other exit = tool error). A tool error is written as
#            "error: <reason>" and is not a finding. A finding is "**high**"; risk_tier.py
#            --gate-report then raises the tier to T2.
# Tests (the rule is in skills/build-with-tests): no signature if no test ran, or if source
#   files changed and no test file did, unless proposal.md or design.md of the change has a
#   line starting "No tests needed:" with the reason.
# T2 only (--tier T2, from risk_tier.py before the gate):
#   sast:     on the diff. Default semgrep; exit 0 none, 1 **high**, other or missing = error.
#   mutation: --mutation-cmd on the changed source files ($CHANGED_SOURCES, comma separated).
#             Evidence for the reviewer, never blocks; output in mutation-report.txt.
# Rules (gate.cmds, and test_files, source_files, audit_cmd, sast_cmd, mutation_cmd in factory.yaml,
#   single or double quoted) are read from the BASE with git show; a flag overrides them. A change
#   that weakens them is still judged by the base rules. No copy on the base: the branch copy,
#   and the report says "**branch**".
# Prefer CI as the gate when the repo has one; this script is the fallback and the local check.
set -euo pipefail

mode="${1:-}"; shift || true
base=""; cmds=""; out=""; report=""; change=""; ignores=(); secrets="auto"; audit="auto"; audit_cmd=""
tier=""; sast_cmd=""; mutation_cmd=""
test_files=""; source_files=""; factory=".factory/factory.yaml"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --base) base="$2"; shift 2;;
    --cmds) cmds="$2"; shift 2;;
    --out) out="$2"; shift 2;;
    --report) report="$2"; shift 2;;
    --change) change="$2"; shift 2;;
    --ignore) ignores+=("$2"); shift 2;;
    --secrets) secrets="$2"; shift 2;;
    --audit) audit="$2"; shift 2;;
    --audit-cmd) audit_cmd="$2"; shift 2;;
    --tier) tier="$2"; shift 2;;
    --sast-cmd) sast_cmd="$2"; shift 2;;
    --mutation-cmd) mutation_cmd="$2"; shift 2;;
    --factory) factory="$2"; shift 2;;
    --test-files) test_files="$2"; shift 2;;
    --source-files) source_files="$2"; shift 2;;
    *) echo "unknown argument: $1" >&2; exit 2;;
  esac
done

SECRET_RULES='AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----|gh[pousr]_[A-Za-z0-9]{30,}|xox[abprs]-[A-Za-z0-9-]{10,}|sk_live_[A-Za-z0-9]{16,}|(api[_-]?key|secret|passw(or)?d|token)["'"'"']?[[:space:]]*[:=][[:space:]]*["'"'"'][^"'"'"' ]{12,}["'"'"']'

# Added lines as "file<TAB>line<TAB>text". awk only splits; the matching is grep -E.
added_lines() {
  git diff -U0 --no-color "$1..$2" | awk '
    index($0, "+++ b/") == 1 { f = substr($0, 7); next }
    index($0, "@@") == 1 { split($3, a, ","); n = substr(a[1], 2) + 0; next }
    index($0, "+") == 1 && index($0, "+++") != 1 { print f "\t" n "\t" substr($0, 2); n++ }'
}

audit_parse() { # $1 kind (npm|pip), $2 json file -> "high N" | "none" | "error <reason>"
  python3 - "$1" "$2" <<'PY'
import json, sys
kind, path = sys.argv[1], sys.argv[2]
try:
    data = json.load(open(path))
except Exception:
    print("error output is not JSON (tool failed: network, missing lockfile or install)"); sys.exit()
if kind == "npm":
    if "error" in data:
        e = data["error"]
        print("error " + str(e.get("code") or e.get("summary") or e)[:120] if isinstance(e, dict) else "error " + str(e)[:120]); sys.exit()
    v = (data.get("metadata") or {}).get("vulnerabilities")
    if v is None:
        print("error unexpected npm audit output"); sys.exit()
    n = int(v.get("high", 0)) + int(v.get("critical", 0))
else:
    deps = data.get("dependencies") if isinstance(data, dict) else None
    if deps is None:
        print("error unexpected pip-audit output"); sys.exit()
    n = sum(len(d.get("vulns", [])) for d in deps)
print(f"high {n}" if n else "none")
PY
}

if [[ "$mode" == "run" ]]; then
  [[ -n "$base" && -n "$cmds" && -n "$out" ]] || { echo "usage: gate.sh run --base B --cmds F --out R" >&2; exit 2; }
  [[ -z "$(git status --porcelain --untracked-files=no -- . ':(exclude)openspec')" ]] || { echo "BLOCKED: uncommitted changes outside openspec/; the signature must belong to a commit" >&2; exit 3; }
  head_sha="$(git rev-parse HEAD)"; base_sha="$(git rev-parse "$base")"
  if ! git merge-base --is-ancestor "$base_sha" "$head_sha"; then
    echo "BLOCKED: HEAD does not include base $base ($base_sha). Merge the base and run again." >&2; exit 3
  fi
  logdir="$(mktemp -d)"; trap 'rm -rf "$logdir"' EXIT
  # The rules that judge the change come from the BASE, never from the change itself.
  # Not on the base (first install): use the branch copy and say so in the report.
  if git cat-file -e "$base_sha:./$cmds" 2>/dev/null; then
    git show "$base_sha:./$cmds" > "$logdir/gate.cmds"; cmds="$logdir/gate.cmds"; rules_line="base \`$base_sha\` (gate.cmds and factory.yaml)"
  elif [[ -f "$cmds" ]]; then rules_line="**branch** (first install: no gate.cmds on the base)"
  else echo "usage: --cmds file not found: $cmds" >&2; exit 2; fi
  cfg() { git show "$base_sha:./$factory" 2>/dev/null | sed -n -E "s/^[[:space:]]*$1:[[:space:]]*\"([^\"]*)\".*/\1/p;s/^[[:space:]]*$1:[[:space:]]*'([^']*)'.*/\1/p" | head -1; }
  for k in test_files source_files audit_cmd sast_cmd mutation_cmd; do
    [[ -n "${!k}" ]] || printf -v "$k" '%s' "$(cfg "$k")"
  done
  def_test='(^|/)(tests?|__tests__|spec)/|(^|/)test_[^/]*$|_test\.[a-z]+$|\.(test|spec)\.[a-z]+$'
  def_src='\.(py|js|jsx|ts|tsx|go|java|kt|rb|php|rs|cs|swift|scala|c|cc|cpp|h)$'
  test_files="${test_files:-$def_test}"; source_files="${source_files:-$def_src}"
  result="pass"; i=0; rows=""

  # 1. Secret scan.
  secret_line="skipped (off)"; found=""
  if [[ "$secrets" != "off" ]]; then
    if [[ "$secrets" == "auto" ]] && command -v gitleaks >/dev/null; then
      if gitleaks detect --no-banner --redact --log-opts "$base_sha..$head_sha" </dev/null >/dev/null 2>&1; then
        secret_line="none (gitleaks)"
      else found="gitleaks finding (run gitleaks locally to see it, redacted)"; fi
    else
      found="$(added_lines "$base_sha" "$head_sha" | grep -v 'factory:allow-secret' \
        | grep -Ei -- "$(printf '\t')[0-9]+$(printf '\t').*($SECRET_RULES)" | cut -f1,2 | tr '\t' ':' | tr '\n' ' ' || true)"
      [[ -n "$found" ]] || secret_line="none (grep -E rules)"
    fi
    if [[ -n "$found" ]]; then secret_line="**FOUND** at $found"; result="blocked"; fi
  fi

  # 2. Dependency audit, only when a manifest changed.
  audit_line="skipped (off)"
  if [[ "$audit" != "off" ]]; then
    changed="$(git diff --name-only "$base_sha..$head_sha")"
    py='(^|/)(requirements[^/]*\.txt|pyproject\.toml|poetry\.lock|Pipfile\.lock)$'
    js='(^|/)(package\.json|package-lock\.json|npm-shrinkwrap\.json)$'
    if [[ -n "$audit_cmd" ]]; then
      set +e; bash -c "$audit_cmd" </dev/null >"$logdir/audit.log" 2>&1; code=$?; set -e
      case $code in
        0) audit_line="none (\`$audit_cmd\`)";;
        1) audit_line="**high** (\`$audit_cmd\` reported a finding; raises the tier to T2)";;
        *) audit_line="error: \`$audit_cmd\` exited $code (tool error, not a finding)";;
      esac
    elif grep -Eq "$py" <<<"$changed"; then
      if command -v pip-audit >/dev/null; then
        acmd="pip-audit -f json"; [[ -f requirements.txt ]] && acmd="pip-audit -f json -r requirements.txt"
        bash -c "$acmd" </dev/null >"$logdir/audit.json" 2>"$logdir/audit.err" || true
        verdict="$(audit_parse pip "$logdir/audit.json")"
      else verdict="skipped Python manifest changed, pip-audit not installed"; fi
    elif grep -Eq "$js" <<<"$changed"; then
      if command -v npm >/dev/null; then
        acmd="npm audit --json"
        npm audit --json </dev/null >"$logdir/audit.json" 2>"$logdir/audit.err" || true
        verdict="$(audit_parse npm "$logdir/audit.json")"
      else verdict="skipped Node manifest changed, npm not installed"; fi
    else verdict="skipped no dependency manifest changed"; fi
    if [[ -z "$audit_cmd" ]]; then
      case "$verdict" in
        high*) audit_line="**high** (${verdict#high } high or critical, \`$acmd\`; raises the tier to T2)";;
        none) audit_line="none (\`$acmd\`)";;
        error*) audit_line="error: ${verdict#error } (\`$acmd\`; tool error, not a finding)";;
        skipped*) audit_line="skipped (${verdict#skipped })";;
      esac
    fi
  fi

  # 3. Tests: every command, stdin closed, even after a failure. Skipped if a secret blocked.
  if [[ "$result" != "blocked" ]]; then
    while IFS= read -r cmd <&3 || [[ -n "$cmd" ]]; do
      [[ -z "$cmd" || "$cmd" == \#* ]] && continue
      i=$((i+1))
      if bash -c "$cmd" </dev/null >"$logdir/$i.log" 2>&1; then code=0; else code=$?; result="fail"; fi
      rows+="| $i | \`$cmd\` | $code |"$'\n'
    done 3< "$cmds"
    [[ $i -gt 0 ]] || { echo "BLOCKED: --cmds has no commands" >&2; exit 3; }
  fi
  ran="$( { cat "$logdir"/[0-9]*.log 2>/dev/null || true; } | grep -Eo 'Ran [0-9]+ tests?|[0-9]+ passed' | tr '\n' ';' || true)"
  # 4. Tests really ran, and source changes come with test changes (or a written reason).
  nran="$( { grep -Eo '[0-9]+' <<<"$ran" || true; } | awk '{ s += $1 } END { print s + 0 }')"
  [[ "$result" == "blocked" || "${nran:-0}" -gt 0 ]] || { result="fail"; ran="**none** (no test ran; no signature)"; }
  files="$(git diff --name-only --diff-filter=d "$base_sha..$head_sha" -- . ':(exclude)openspec')"
  srcs="$(grep -E "$source_files" <<<"$files" | grep -Ev "$test_files" || true)"
  tests_line="not needed (no source file changed)"
  if [[ -n "$srcs" ]]; then
    if grep -Eq "$test_files" <<<"$files"; then tests_line="yes"
    elif reason="$( { cat "$(dirname "$out")"/{proposal,design}.md 2>/dev/null || true; } | grep -m1 '^No tests needed:')"; then
      tests_line="justified (${reason#No tests needed: })"
    else tests_line="**no** (source changed without a test file; no signature)"; result="fail"; fi
  fi
  # 5. T2 only: SAST on the diff (a finding is high) and mutation testing as evidence.
  sast_line="skipped (tier ${tier:-not given})"; mut_line="$sast_line"
  if [[ "$tier" == "T2" && "$result" != "blocked" ]]; then
    scmd="${sast_cmd:-semgrep scan --config auto --baseline-commit $base_sha --severity ERROR --error --quiet}"
    set +e; bash -c "$scmd" </dev/null >"$logdir/sast.log" 2>&1; code=$?; set -e
    case $code in
      0) sast_line="none (\`$scmd\`)";; 1) sast_line="**high** (\`$scmd\` reported a finding; the Reviewer resolves it)";;
      127) sast_line="error: ${scmd%% *} not installed (tool error, not a finding)";;
      *) sast_line="error: \`$scmd\` exited $code (tool error, not a finding)";;
    esac
    if [[ -z "$mutation_cmd" ]]; then mut_line="skipped (no mutation_cmd configured)"
    elif [[ -z "$srcs" ]]; then mut_line="skipped (no source file changed)"
    else
      set +e; CHANGED_SOURCES="$(paste -sd, - <<<"$srcs")" bash -c "$mutation_cmd" </dev/null >"$(dirname "$out")/mutation-report.txt" 2>&1; code=$?; set -e
      [[ $code -eq 127 ]] && mut_line="error: \`$mutation_cmd\` not found (tool error)" \
        || mut_line="ran, exit $code (evidence, not a gate): surviving mutants in mutation-report.txt"
    fi
  fi
  mkdir -p "$(dirname "$out")"
  cat > "$out" <<REPORT
# Gate report

<!-- written by gate.sh; do not edit by hand -->

- Result: **$result**
- Signed head: \`$head_sha\`
- Base included: \`$base_sha\` ($base)
- Date: $(date -Iseconds)
- Rules from: $rules_line
- Commands run: $i
- Tests detected: ${ran}
- Tests changed with the source: $tests_line
- SAST (T2): $sast_line
- Mutation (T2): $mut_line
- Secret scan: $secret_line
- Dependency audit: $audit_line

| # | Command | Exit |
|---|---|---|
$rows
Validity rule: the signature holds while \`git log $head_sha..HEAD\` has no commits outside openspec, specs and docs.
REPORT
  echo "gate $result on $head_sha -> $out"
  [[ "$result" != "blocked" ]] || { echo "BLOCKED: possible secret in the diff; remove it (and rotate it) before signing" >&2; exit 3; }
  [[ "$result" == "pass" ]] || exit 1
  exit 0
fi

if [[ "$mode" == "verify" ]]; then
  if [[ -z "$report" && -n "$change" ]]; then
    report="openspec/changes/$change/gate-report.md"
    if [[ ! -f "$report" ]]; then
      report="$(ls -d openspec/changes/archive/*-"$change"/gate-report.md 2>/dev/null | sort | tail -1 || true)"
    fi
  fi
  [[ -n "$report" && -f "$report" ]] || { echo "usage: gate.sh verify --report R | --change ID (report not found)" >&2; exit 2; }
  signed="$(grep -Eo 'Signed head: `[0-9a-f]{40}`' "$report" | grep -Eo '[0-9a-f]{40}')" || { echo "INVALID: the report has no signed head"; exit 1; }
  grep -q 'Result: \*\*pass\*\*' "$report" || { echo "INVALID: the result is not pass"; exit 1; }
  git cat-file -e "$signed^{commit}" 2>/dev/null || { echo "INVALID: signed head $signed is not in this repo"; exit 1; }
  [[ ${#ignores[@]} -gt 0 ]] || ignores=(specs openspec docs)
  pathspec=(.); for d in "${ignores[@]}"; do pathspec+=(":!$d"); done
  extra="$(git log --oneline "$signed..HEAD" -- "${pathspec[@]}")"
  if [[ -n "$extra" ]]; then echo "STALE: application commits after $signed:"; echo "$extra"; exit 1; fi
  echo "VALID: the signature of $signed covers HEAD $(git rev-parse --short HEAD) ($report)"; exit 0
fi

echo "usage: gate.sh run|verify ..." >&2; exit 2

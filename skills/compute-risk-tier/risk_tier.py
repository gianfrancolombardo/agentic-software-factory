#!/usr/bin/env python3
"""Compute the risk tier (T0/T1/T2) of a change from the git diff.

Usage:
  python3 risk_tier.py --base origin/main [--head HEAD] [--rules risk.yaml] [--min-tier T1]
                       [--gate-report openspec/changes/<id>/gate-report.md]

Rules:
  - risk.yaml is read from the base branch (git show <base>:<path>), not from the change.
  - The highest matching tier wins.
  - --min-tier lets an agent or a person RAISE the tier. It never lowers it.
  - Prints JSON with tier, reasons and counts, to paste into the PR or the gate report.

Uses the standard library plus PyYAML (pip install pyyaml). If PyYAML is missing,
pass the rules as JSON with --rules risk.json.
"""
import argparse
import fnmatch
import json
import re
import subprocess
import sys

ORDER = {"T0": 0, "T1": 1, "T2": 2}


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


def load_rules(path, base):
    """Rules come from the BASE branch, so a change cannot loosen the rules that judge it.
    If the base has none (first install), use the working copy and say so in the output."""
    source = f"base {base}"
    try:
        text = git("show", f"{base}:./{path}")
    except subprocess.CalledProcessError:
        with open(path, encoding="utf-8") as f:
            text = f.read()
        source = "branch (first install: no rules on the base)"
    if path.endswith(".json"):
        return json.loads(text), source
    try:
        import yaml  # type: ignore
    except ImportError:
        sys.exit("PyYAML is missing: pip install pyyaml, or pass rules as .json")
    return (yaml.safe_load(text) or {}), source


def match(path, patterns):
    p = "/" + path
    return any(
        fnmatch.fnmatch(path, g) or fnmatch.fnmatch(p, "/" + g.lstrip("/")) or fnmatch.fnmatch(p, g)
        for g in patterns or []
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--head", default="HEAD")
    ap.add_argument("--rules", default="risk.yaml")
    ap.add_argument("--min-tier", choices=list(ORDER), default="T0")
    ap.add_argument("--gate-report", help="gate-report.md; a high dependency audit raises to T2")
    a = ap.parse_args()

    r, rules_source = load_rules(a.rules, a.base)
    rng = f"{a.base}...{a.head}"
    files, app_files, app_lines = [], [], 0
    not_app = r.get("not_application", [])
    for line in git("diff", "--numstat", rng).splitlines():
        added, deleted, path = line.split("\t", 2)
        files.append(path)
        if not match(path, not_app):
            app_files.append(path)
            if added != "-":
                app_lines += int(added) + int(deleted)

    reasons, tier = [], "T1"

    # T0: the entire diff is in harmless zones, or a small change in allowed files.
    t0_paths = r.get("t0_if_all_in", [])
    t0_small = r.get("t0_small", {}) or {}
    if files and all(match(f, t0_paths) for f in files):
        tier = "T0"
        reasons.append("entire diff is in T0 zones")
    elif files and t0_small and all(match(f, t0_paths + t0_small.get("files", [])) for f in files) \
            and len(app_files) <= int(t0_small.get("max_files", 0)):
        tier = "T0"
        reasons.append("small change in allowed T0 files")

    # T2 by path and domain.
    for f in files:
        if match(f, r.get("t2_paths", [])):
            tier = "T2"
            reasons.append(f"T2 path: {f}")
        elif match(f, r.get("t2_domains", [])):
            tier = "T2"
            reasons.append(f"sensitive domain: {f}")

    # T2 by size.
    lim = r.get("t2_size", {}) or {}
    if len(app_files) > int(lim.get("app_files_over", 10**9)):
        tier = "T2"
        reasons.append(f"{len(app_files)} application files")
    if app_lines > int(lim.get("app_lines_over", 10**9)):
        tier = "T2"
        reasons.append(f"{app_lines} application lines")

    # T2 when tests get weaker: a deleted test file, or fewer assertions than before.
    test_globs = r.get("test_files", []) or []
    if test_globs:
        for path in git("diff", "--diff-filter=D", "--name-only", rng).splitlines():
            if match(path, test_globs):
                tier = "T2"
                reasons.append(f"test file deleted: {path}")
        assert_re = re.compile(r.get("assert_regex", r"\bassert|expect\("))
        balance, current = {}, None
        for line in git("diff", "-U0", rng).splitlines():
            if line.startswith(("+++ ", "--- ")):
                if line.startswith(("+++ b/", "--- a/")):
                    current = line[6:]
                continue
            if current and match(current, test_globs) and line[:1] in "+-" and assert_re.search(line[1:]):
                balance[current] = balance.get(current, 0) + (1 if line[0] == "+" else -1)
        for path, n in balance.items():
            if n < 0:
                tier = "T2"
                reasons.append(f"{-n} assertion(s) removed in {path}")

    # T2 by patterns in added lines (mass deletes, raw SQL, and so on).
    pats = r.get("t2_patterns", []) or []
    if pats:
        diff = git("diff", "-U0", rng)
        current = None
        for line in diff.splitlines():
            if line.startswith("+++ b/"):
                current = line[6:]
            elif line.startswith("+") and not line.startswith("+++") and current:
                for p in pats:
                    if (not p.get("paths") or match(current, p["paths"])) and re.search(p["regex"], line[1:]):
                        tier = "T2"
                        reasons.append(f"pattern '{p.get('name', p['regex'])}' in {current}")

    # A high dependency audit or SAST finding in the gate report raises, never lowers.
    if a.gate_report:
        with open(a.gate_report, encoding="utf-8") as f:
            text = f.read()
        for label in ("Dependency audit", "SAST (T2)"):
            if f"{label}: **high**" in text:
                tier = "T2"
                reasons.append(f"{label.split(' (')[0]} found a high finding")

    # Raise, never lower.
    if ORDER[a.min_tier] > ORDER[tier]:
        reasons.append(f"raised by hand to {a.min_tier}")
        tier = a.min_tier

    if tier != "T0":
        reasons = [x for x in reasons if x not in ("entire diff is in T0 zones", "small change in allowed T0 files")]
    if tier == "T1" and not reasons:
        reasons.append("product change with no T0 or T2 signals")

    print(json.dumps({
        "tier": tier,
        "rules_from": rules_source,
        "reasons": sorted(set(reasons)),
        "files": len(files),
        "app_files": len(app_files),
        "app_lines": app_lines,
        "base": git("rev-parse", a.base).strip(),
        "head": git("rev-parse", a.head).strip(),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

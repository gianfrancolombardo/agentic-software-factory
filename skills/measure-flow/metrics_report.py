#!/usr/bin/env python3
"""Record and summarize factory metrics (metrics.jsonl).

Standard library only.

Record one transition (called by move-state; the time comes from the system clock):
  metrics_report.py record --change <id> --from "<state>" --to "<state>" --role <role>
                           --evidence "<link, SHA or command>" [--tier T1] [--tokens N] [--file PATH]
  --evidence is required on every line but the first: with no tracker, this file is the one
  history of the change (the current state is its last line). After 3 gate failures or 3
  review rounds it refuses everything except Decision pending (or Blocked).
  --from is omitted only for the first line (to Intake). The transition must be in FLOW
  below; Decision pending and Blocked return only to the state they came from.
  The file is found in openspec/changes/<id>/ or, once archived, in
  openspec/changes/archive/<date>-<id>/.

Print the state machine as Mermaid (the source of docs/state-machine.md):
  metrics_report.py machine

Record a non-transition event (clock time from the system):
  metrics_report.py event --change <id> --event <name> [--tier T0] [--file PATH]
  Names: would-have-auto-merged, revert, hotfix, escaped-bug.

T0 shadow review (agreed / disagreed / pending in a date window):
  metrics_report.py t0-shadow [paths or globs ...] [--since YYYY-MM-DD] [--until YYYY-MM-DD] [--json]
  Exit 0 only when at least one call is decided, every decided call is agreed, and none are pending.

Report:
  metrics_report.py [paths or globs ...] [--json] [--human-states "A|B"]
  Default path: openspec/changes/**/metrics.jsonl
  Tokens are optional: counted when present, never treated as missing.

Exit codes: 0 ok, 1 no records found (report) or transition refused (record) or shadow window not clean, 2 bad input.
"""
import argparse
import glob
import json
import os
import statistics
import sys
from collections import defaultdict
from datetime import datetime

DEFAULT_GLOB = "openspec/changes/**/metrics.jsonl"
HUMAN_STATES = ["Brief awaiting OK", "Decision pending", "Ready to merge",
                "Integrated, awaiting deploy"]
DONE_STATE = "In production"
MERGE_STATES = ["Integrated, awaiting deploy", "In production"]
REWORK = {("Tests running", "Building with tests"), ("In review", "Building with tests")}
BUILD_START = "Writing the brief"
BUILD_END = ["Ready to merge", "Archiving the spec"]  # first one reached wins, in this order
# The state machine. Single source: docs/state-machine.md is generated from it
# with `metrics_report.py machine`. (to, label) per state.
FLOW = {
    "Intake": [("Writing the brief", "ready ticket, routed"), ("Discarded", "human: not wanted")],
    "Writing the brief": [("Brief awaiting OK", "proposal.md and draft PR ready")],
    "Brief awaiting OK": [("Writing the spec", "human OK"), ("Writing the brief", "human asks for changes"),
                          ("Discarded", "human rejects")],
    "Writing the spec": [("Building with tests", "openspec validate passes")],
    "Building with tests": [("Tests running", "self-check and verify-change ok")],
    "Tests running": [("In review", "gate pass, tier T1 or T2"), ("Archiving the spec", "gate pass, tier T0"),
                      ("Building with tests", "gate fail")],
    "In review": [("Archiving the spec", "APPROVE on the signed SHA"), ("Building with tests", "REQUEST_CHANGES"),
                  ("Tests running", "signature stale")],
    "Archiving the spec": [("Ready to merge", "spec archived"), ("Writing the spec", "spec conflicts")],
    "Ready to merge": [("Integrated, awaiting deploy", "human merges (or auto-merge if enabled)"),
                       ("Tests running", "base moved, HEAD changed")],
    "Integrated, awaiting deploy": [("In production", "human deploy OK")],
    "In production": [],
    "Discarded": [],
}
SCOPE_FROM = list(FLOW)[3:9]  # Writing the spec .. Ready to merge: back to Writing the brief
MAX_ROUNDS = 3  # gate failures or review rounds before a human decides
DECISION_FROM = ["Intake", "Writing the brief", "Writing the spec", "Building with tests", "In review"]
SIDE = ["Decision pending", "Blocked"]  # return only to the state they came from
STATES = list(FLOW) + SIDE
CLOSED = ["In production", "Discarded"]


def parse_ts(value, where):
    try:
        ts = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        raise SystemExit(f"bad timestamp {value!r} in {where}")
    if ts.tzinfo is None:
        raise SystemExit(f"timestamp without timezone {value!r} in {where}")
    return ts


def tokens_of(rec):
    t = rec.get("tokens")
    if isinstance(t, bool) or not isinstance(t, (int, float)) or t < 0:
        return None
    return t


def load(paths):
    files = []
    for p in paths:
        files.extend(sorted(glob.glob(p, recursive=True)) or ([p] if not any(c in p for c in "*?[") else []))
    records = []
    for f in dict.fromkeys(files):
        try:
            with open(f, encoding="utf-8") as fh:
                for n, line in enumerate(fh, 1):
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        rec = json.loads(line)
                    except json.JSONDecodeError:
                        raise SystemExit(f"invalid JSON in {f}:{n}")
                    rec["_where"] = f"{f}:{n}"
                    records.append(rec)
        except FileNotFoundError:
            raise SystemExit(f"file not found: {f}")
    return files, records


def fmt(seconds):
    if seconds is None:
        return "-"
    m = int(round(seconds / 60))
    d, m = divmod(m, 1440)
    h, m = divmod(m, 60)
    return (f"{d}d " if d else "") + f"{h}h {m:02d}m"


def stats(values):
    if not values:
        return {"n": 0, "median": None, "max": None, "total": None}
    return {"n": len(values), "median": statistics.median(values),
            "max": max(values), "total": sum(values)}


def build(records, human_states):
    by_change = defaultdict(list)
    usage, shares, events, warnings = [], [], [], []
    for r in records:
        kind = r.get("type", "transition")
        if kind == "transition":
            for key in ("ts", "change", "to"):
                if key not in r:
                    raise SystemExit(f"transition without {key!r} at {r['_where']}")
            r["_ts"] = parse_ts(r["ts"], r["_where"])
            by_change[r["change"]].append(r)
        elif kind == "usage":
            usage.append(r)
        elif kind == "usage_share":
            shares.append(r)
        elif kind == "event":
            events.append(r)
        else:
            warnings.append(f"unknown record type {kind!r} at {r['_where']}")

    state_time = defaultdict(list)
    changes = {}
    tok_role = defaultdict(lambda: {"tokens": 0, "records": 0})
    tok_tier = defaultdict(lambda: {"tokens": 0, "records": 0})
    review_tier = defaultdict(lambda: {"tokens": 0, "records": 0, "rounds": 0})

    def add_tokens(bucket, t):
        if t is not None:
            bucket["tokens"] += t
            bucket["records"] += 1

    for cid, recs in by_change.items():
        recs.sort(key=lambda r: r["_ts"])
        tier = next((r["tier"] for r in reversed(recs) if r.get("tier")), "unknown")
        info = {"tier": tier, "start": recs[0]["_ts"], "last": recs[-1]["_ts"],
                "current": recs[-1]["to"], "human_wait": 0.0, "blocked": 0.0,
                "rework": 0, "review_rounds": 0, "tokens": 0, "incidents": 0,
                "lead": None, "to_merge": None, "build": None}
        start = next((r["_ts"] for r in recs if r["to"] == BUILD_START), None)
        for end_state in BUILD_END:
            end = next((r["_ts"] for r in recs if r["to"] == end_state), None)
            if start and end:
                info["build"] = (end - start).total_seconds()
                break
        for i, r in enumerate(recs):
            if i and r.get("from") and r["from"] != recs[i - 1]["to"]:
                warnings.append(f"{cid}: gap, {recs[i-1]['to']!r} then from {r['from']!r} at {r['_where']}")
            if (r.get("from"), r["to"]) in REWORK:
                info["rework"] += 1
            if r["to"] == "In review":
                info["review_rounds"] += 1
            if i + 1 < len(recs):
                dur = (recs[i + 1]["_ts"] - r["_ts"]).total_seconds()
                if dur < 0:
                    raise SystemExit(f"{cid}: time goes backwards at {recs[i+1]['_where']}")
                state_time[r["to"]].append(dur)
                if r["to"] in human_states:
                    info["human_wait"] += dur
                if r["to"] == "Blocked":
                    info["blocked"] += dur
            if r["to"] == DONE_STATE and info["lead"] is None:
                info["lead"] = (r["_ts"] - info["start"]).total_seconds()
            if r["to"] in MERGE_STATES and info["to_merge"] is None:
                info["to_merge"] = (r["_ts"] - info["start"]).total_seconds()
            role = r.get("by", "unknown")
            if role == "human":
                continue  # people do not spend tokens; their time is human wait
            t = tokens_of(r)
            add_tokens(tok_role[role], t)
            add_tokens(tok_tier[tier], t)
            info["tokens"] += t or 0
            if r.get("from") == "In review":
                add_tokens(review_tier[tier], t)
        review_tier[tier]["rounds"] += info["review_rounds"]
        changes[cid] = info

    for u in usage:
        t = tokens_of(u)
        add_tokens(tok_role[u.get("role", "unknown")], t)
        cid = u.get("change")
        tier = changes.get(cid, {}).get("tier", "unknown") if cid else "no change"
        add_tokens(tok_tier[tier], t)
        if cid in changes:
            changes[cid]["tokens"] += t or 0
        if u.get("state") == "In review":
            add_tokens(review_tier[tier], t)

    share = defaultdict(dict)
    for s in shares:
        share[s.get("period", "?")][s.get("role", "unknown")] = s.get("share_pct")

    ev = defaultdict(int)
    for e in events:
        ev[e.get("event", "unknown")] += 1
        if e.get("change") in changes and e.get("event") in ("revert", "hotfix", "escaped-bug"):
            changes[e["change"]]["incidents"] += 1

    return {"changes": changes, "state_time": {k: stats(v) for k, v in state_time.items()},
            "tokens_by_role": dict(tok_role), "tokens_by_tier": dict(tok_tier),
            "review_by_tier": dict(review_tier), "usage_share": dict(share),
            "events": dict(ev), "warnings": warnings}


def render(rep, files):
    out = ["# Factory metrics", "", f"Files read: {len(files)}. Changes: {len(rep['changes'])}.", ""]
    ch = rep["changes"]
    leads = [c["lead"] for c in ch.values() if c["lead"] is not None]
    merges = [c["to_merge"] for c in ch.values() if c["to_merge"] is not None]
    waits = [c["human_wait"] for c in ch.values() if c["to_merge"] is not None]
    out += ["## Flow", "",
            "| Metric | Median | Max | n |", "|---|---|---|---|",
            f"| Lead time (Intake to In production) | {fmt(stats(leads)['median'])} | {fmt(stats(leads)['max'])} | {len(leads)} |",
            f"| Time to merge (Intake to merged) | {fmt(stats(merges)['median'])} | {fmt(stats(merges)['max'])} | {len(merges)} |",
            f"| Human wait per merged change | {fmt(stats(waits)['median'])} | {fmt(stats(waits)['max'])} | {len(waits)} |", ""]
    out += ["## Time per state (closed stays only)", "",
            "| State | Median | Max | Total | Stays |", "|---|---|---|---|---|"]
    for state, s in sorted(rep["state_time"].items(), key=lambda kv: -(kv[1]["total"] or 0)):
        out.append(f"| {state} | {fmt(s['median'])} | {fmt(s['max'])} | {fmt(s['total'])} | {s['n']} |")
    out += ["", "## Changes", "",
            "| Change | Tier | Now | Review rounds | Rework | Reverts or hotfixes | Brief to ready | Lead time | Human wait | Blocked | Tokens |",
            "|---|---|---|---|---|---|---|---|---|---|---|"]
    for cid, c in sorted(ch.items(), key=lambda kv: kv[1]["start"]):
        tok = f"{c['tokens']:,}" if c["tokens"] else "-"
        out.append(f"| {cid} | {c['tier']} | {c['current']} | {c['review_rounds']} | {c['rework']} | {c['incidents']} | "
                   f"{fmt(c['build'])} | {fmt(c['lead'])} | {fmt(c['human_wait'])} | {fmt(c['blocked'])} | {tok} |")

    def tok_table(title, data, extra=False):
        rows = [f"## {title}", "", "| Key | Tokens | Records with tokens |"
                + (" Review rounds |" if extra else ""),
                "|---|---|---|" + ("---|" if extra else "")]
        data = {k: v for k, v in data.items() if v["records"] or v.get("rounds")}
        if not data:
            return [f"## {title}", "", "No tokens recorded (optional field).", ""]
        for k, v in sorted(data.items()):
            rows.append(f"| {k} | {v['tokens']:,} | {v['records']} |"
                        + (f" {v['rounds']} |" if extra else ""))
        return rows + [""]

    out += [""] + tok_table("Tokens by role", rep["tokens_by_role"])
    out += tok_table("Tokens by tier", rep["tokens_by_tier"])
    out += tok_table("Review cost by tier", rep["review_by_tier"], extra=True)
    if rep["usage_share"]:
        out += ["## Platform usage share by role (as reported by the platform)", "",
                "| Period | Role | Share |", "|---|---|---|"]
        for period, roles in sorted(rep["usage_share"].items()):
            for role, pct in sorted(roles.items()):
                out.append(f"| {period} | {role} | {pct}% |")
        out.append("")
    if rep["events"]:
        out += ["## Events", ""] + [f"- {k}: {v}" for k, v in sorted(rep["events"].items())] + [""]
    if rep["warnings"]:
        out += ["## Warnings", ""] + [f"- {w}" for w in rep["warnings"]] + [""]
    out.append("Tokens are counted only where the platform exposed them. This script never estimates.")
    return "\n".join(out)


def change_path(change):
    """Active folder, else the newest archived one (openspec/changes/archive/<date>-<id>/)."""
    active = f"openspec/changes/{change}"
    if os.path.isdir(active):
        return f"{active}/metrics.jsonl"
    archived = sorted(glob.glob(f"openspec/changes/archive/*-{glob.escape(change)}"))
    return f"{archived[-1]}/metrics.jsonl" if archived else f"{active}/metrics.jsonl"


def machine():
    ids = {st: "".join(ch for ch in st.title() if ch.isalnum()) for st in STATES}
    out = ["stateDiagram-v2", "    direction TB"]
    out += [f'    state "{st}" as {ids[st]}' for st in STATES]
    out.append(f'    [*] --> {ids["Intake"]}: a request arrives')
    for st, edges in FLOW.items():
        out += [f"    {ids[st]} --> {ids[to]}: {label}" for to, label in edges]
    out += [f"    {ids[st]} --> {ids['Decision pending']}" for st in DECISION_FROM]
    out.append(f"    note left of {ids['Writing the brief']}")
    out += ["        Scope change: back here from", "        " + ", ".join(SCOPE_FROM[:4]) + ",",
            "        " + ", ".join(SCOPE_FROM[4:]) + ".", "    end note"]
    out += [f'    {ids["In production"]} --> [*]', f'    {ids["Discarded"]} --> [*]',
            f"    note right of {ids['Decision pending']}", "        Returns only to the state that raised it.",
            "    end note", f"    note right of {ids['Blocked']}",
            "        From any open state. Returns only to the state it came from.", "    end note"]
    print("\n".join(out))
    return 0


def record(argv):
    ap = argparse.ArgumentParser(prog="metrics_report.py record")
    ap.add_argument("--change", required=True)
    ap.add_argument("--from", dest="frm")
    ap.add_argument("--to", required=True)
    ap.add_argument("--role", required=True)
    ap.add_argument("--evidence", help="a link, a SHA or a command; required except on the first line")
    ap.add_argument("--tier", choices=["T0", "T1", "T2"])
    ap.add_argument("--tokens", type=int, help="only if the platform shows the number")
    ap.add_argument("--file", help="default: openspec/changes/<change>/metrics.jsonl")
    a = ap.parse_args(argv)
    path = a.file or change_path(a.change)
    if not os.path.isdir(os.path.dirname(path) or "."):
        print(f"error: {os.path.dirname(path)} does not exist; run `openspec new change {a.change}` first", file=sys.stderr)
        return 2
    for name in (a.frm, a.to):
        if name is not None and name not in STATES:
            print(f"error: unknown state {name!r}. Valid: {', '.join(STATES)}", file=sys.stderr)
            return 2
    if a.frm is not None and not a.evidence:
        print("error: --evidence is required (no evidence, no transition)", file=sys.stderr)
        return 2
    if a.tokens is not None and a.tokens < 0:
        print("error: --tokens must be >= 0", file=sys.stderr)
        return 2
    last, origin, gate_fails, review_fails = None, None, 0, 0  # current state; side-state origin; rounds
    try:
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    rec = json.loads(line)
                    if rec.get("type", "transition") == "transition" and rec.get("change") == a.change:
                        if rec["to"] in SIDE and rec.get("from") not in SIDE:
                            origin = rec.get("from")
                        if rec.get("from") == "Decision pending":
                            gate_fails = review_fails = 0  # a human answered: the count starts again
                        gate_fails += (rec.get("from"), rec["to"]) == ("Tests running", "Building with tests")
                        review_fails += (rec.get("from"), rec["to"]) == ("In review", "Building with tests")
                        last = rec["to"]
    except FileNotFoundError:
        pass
    except (json.JSONDecodeError, KeyError):
        print(f"error: {path} has a broken line; fix it before recording", file=sys.stderr)
        return 2
    if last is None:
        ok, why = a.frm is None and a.to == "Intake", "the first line must go to Intake without --from"
    elif a.frm != last:
        ok, why = False, f"--from must be the current state {last!r}"
    elif a.frm not in SIDE and a.to not in SIDE and max(gate_fails, review_fails) >= MAX_ROUNDS:
        ok, why = False, f"{MAX_ROUNDS} gate failures or review rounds: go to Decision pending with a summary (format (a))"
    elif a.frm in SIDE:
        ok = a.to == origin
        why = f"from {a.frm} the change returns only to {origin!r}"
    elif a.to == "Blocked":
        ok, why = a.frm not in CLOSED, "a closed change cannot be blocked"
    elif a.to == "Decision pending":
        ok, why = a.frm in DECISION_FROM, f"Decision pending is raised only from {', '.join(DECISION_FROM)}"
    else:
        ok = a.to in [t for t, _ in FLOW.get(a.frm, [])] or (a.to == "Writing the brief" and a.frm in SCOPE_FROM)
        why = f"{a.frm} -> {a.to} is not in the state machine"
    if not ok:
        print(f"refused: {why}", file=sys.stderr)
        return 1
    rec = {"ts": datetime.now().astimezone().isoformat(timespec="seconds"), "change": a.change,
           "from": a.frm, "to": a.to, "by": a.role}
    if a.evidence:
        rec["evidence"] = a.evidence
    if a.tier:
        rec["tier"] = a.tier
    if a.tokens is not None:
        rec["tokens"] = a.tokens
    d = os.path.dirname(path)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print(json.dumps(rec, ensure_ascii=False))
    return 0


SHADOW_EVENT = "would-have-auto-merged"
EVENT_NAMES = (SHADOW_EVENT, "revert", "hotfix", "escaped-bug")
MERGED_STATES = ("Integrated, awaiting deploy", "In production")
SHADOW_REJECT = ("Discarded", "Building with tests", "Writing the brief", "Writing the spec", "In review")


def parse_day(value, end=False):
    try:
        d = datetime.fromisoformat(value)
    except ValueError as exc:
        raise SystemExit(f"bad date {value!r}: use YYYY-MM-DD") from exc
    if d.tzinfo is None:
        d = d.replace(tzinfo=datetime.now().astimezone().tzinfo)
    if end and d.hour == 0 and d.minute == 0 and d.second == 0 and d.microsecond == 0:
        d = d.replace(hour=23, minute=59, second=59)
    return d


def append_jsonl(path, rec, change):
    if not os.path.isdir(os.path.dirname(path) or "."):
        print(f"error: {os.path.dirname(path)} does not exist; run `openspec new change {change}` first", file=sys.stderr)
        return 2
    d = os.path.dirname(path)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print(json.dumps(rec, ensure_ascii=False))
    return 0


def event(argv):
    ap = argparse.ArgumentParser(prog="metrics_report.py event")
    ap.add_argument("--change", required=True)
    ap.add_argument("--event", required=True, choices=list(EVENT_NAMES))
    ap.add_argument("--tier", choices=["T0", "T1", "T2"])
    ap.add_argument("--file", help="default: openspec/changes/<change>/metrics.jsonl")
    a = ap.parse_args(argv)
    path = a.file or change_path(a.change)
    rec = {"type": "event", "ts": datetime.now().astimezone().isoformat(timespec="seconds"),
           "change": a.change, "event": a.event}
    if a.tier:
        rec["tier"] = a.tier
    return append_jsonl(path, rec, a.change)


def t0_shadow(argv):
    ap = argparse.ArgumentParser(prog="metrics_report.py t0-shadow")
    ap.add_argument("paths", nargs="*", default=[DEFAULT_GLOB])
    ap.add_argument("--since", help="inclusive start date (YYYY-MM-DD)")
    ap.add_argument("--until", help="inclusive end date (YYYY-MM-DD)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        since = parse_day(a.since) if a.since else None
        until = parse_day(a.until, end=True) if a.until else None
        files, records = load(a.paths)
    except SystemExit as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    for r in records:
        r["_ts"] = parse_ts(r["ts"], r.get("_where", "?"))
    shadows = [r for r in records
               if r.get("type") == "event" and r.get("event") == SHADOW_EVENT
               and (since is None or r["_ts"] >= since)
               and (until is None or r["_ts"] <= until)]
    by_change = defaultdict(list)
    for r in records:
        if r.get("change"):
            by_change[r["change"]].append(r)
    rows = []
    for ev in sorted(shadows, key=lambda r: r["_ts"]):
        cid = ev["change"]
        verdict, reason = "pending", "still waiting for the human merge"
        for r in sorted((x for x in by_change[cid] if x["_ts"] > ev["_ts"]), key=lambda x: x["_ts"]):
            kind = r.get("type", "transition")
            if kind == "event" and r.get("event") in ("revert", "hotfix", "escaped-bug"):
                verdict, reason = "disagreed", f"later {r['event']}"
            elif kind == "transition" and r.get("to") in MERGED_STATES and verdict != "disagreed":
                verdict, reason = "agreed", f"merged ({r['to']})"
            elif kind == "transition" and r.get("to") in SHADOW_REJECT and verdict != "agreed":
                verdict, reason = "disagreed", f"left Ready to merge for {r['to']}"
        rows.append({"change": cid, "ts": ev["ts"], "verdict": verdict, "reason": reason,
                     "where": ev.get("_where")})
    counts = {k: sum(1 for r in rows if r["verdict"] == k) for k in ("agreed", "disagreed", "pending")}
    if a.json:
        print(json.dumps({"files": files, "counts": counts, "calls": rows}, indent=2))
    else:
        out = ["# T0 shadow review", ""]
        if a.since or a.until:
            out.append(f"Window: {a.since or '...'} to {a.until or '...'}.")
            out.append("")
        if not rows:
            out.append("No `would-have-auto-merged` events in this window.")
        else:
            out += [f"- agreed: {counts['agreed']}", f"- disagreed: {counts['disagreed']}",
                    f"- pending: {counts['pending']}", "",
                    "| Change | When | Verdict | Why |", "|---|---|---|---|"]
            out += [f"| {r['change']} | {r['ts']} | {r['verdict']} | {r['reason']} |" for r in rows]
            if counts["disagreed"] == 0 and counts["pending"] == 0 and counts["agreed"] > 0:
                out += ["", "Every decided shadow call in this window was agreed. You may turn `auto_t0` on for the base branch."]
            elif counts["disagreed"]:
                out += ["", "Do not turn `auto_t0` on: at least one shadow call was disagreed."]
            else:
                out += ["", "Do not turn `auto_t0` on yet: wait until pending calls are decided and the window is clean."]
        print("\n".join(out))
    if counts["agreed"] > 0 and counts["disagreed"] == 0 and counts["pending"] == 0:
        return 0
    return 1


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv and argv[0] == "record":
        return record(argv[1:])
    if argv and argv[0] == "machine":
        return machine()
    if argv and argv[0] == "event":
        return event(argv[1:])
    if argv and argv[0] == "t0-shadow":
        return t0_shadow(argv[1:])
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("paths", nargs="*", default=[DEFAULT_GLOB])
    ap.add_argument("--json", action="store_true", help="print JSON instead of Markdown")
    ap.add_argument("--human-states", default="|".join(HUMAN_STATES),
                    help="states owned by the human, separated by |")
    args = ap.parse_args(argv)
    try:
        files, records = load(args.paths)
        if not records:
            print("no metrics records found", file=sys.stderr)
            return 1
        rep = build(records, [s.strip() for s in args.human_states.split("|") if s.strip()])
    except SystemExit as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    if args.json:
        def conv(o):
            return o.isoformat() if isinstance(o, datetime) else str(o)
        print(json.dumps(rep, default=conv, indent=2))
    else:
        print(render(rep, files))
    return 0


if __name__ == "__main__":
    sys.exit(main())

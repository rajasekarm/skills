#!/usr/bin/env python3
"""Check a plan.md task graph and print what can run now.

Usage: python3 graph.py <plan.md>

The Depends column is the graph; Status is the state. Exit 1 means the graph is
broken (cycle, unknown task, wrong status) and must be fixed before running.
"""
import re
import sys
from graphlib import CycleError, TopologicalSorter

STATUSES = {"Draft", "Ready", "In progress", "In review", "Done", "Blocked"}
STARTED = {"In progress", "In review", "Done"}


def cells(line):
    """Split a table row; pipes inside `code` or escaped as \\| stay in their cell."""
    out, quoted, i = "", False, 0
    while i < len(line):
        c = line[i]
        if c == "`":
            quoted = not quoted
        if c == "\\" and line[i + 1:i + 2] == "|":
            out, i = out + "\1", i + 2
            continue
        out += "\1" if c == "|" and quoted else c
        i += 1
    return [s.strip().replace("\1", "|") for s in out.strip().strip("|").split("|")]


def parse(text):
    tasks, problems, graph, held = {}, [], "", {}
    section = milestone = note = ""
    header = []
    for line in text.splitlines():
        if line.startswith("## "):
            section, note, header = line[3:].strip(), "", []
            m = re.match(r"(M\d+):", section)
            milestone = m[1] if m else ""
        elif line.startswith("### "):
            m = re.match(r"### (M\d+/T\d+) notes", line)
            note = m[1] if m else ""
        elif section == "Graph":
            graph += line + "\n"
        elif section == "Open questions" and line.startswith("- "):
            for ref in re.findall(r"M\d+/T\d+", line.rpartition("blocks")[2] if "blocks" in line else ""):
                held[ref] = "open question"
        elif note and re.match(r"\s*- \*\*Open\b", line):
            held[note] = "open decision in its notes"
        elif milestone and re.match(r"\| *Task *\|", line):
            header = cells(line)
        elif milestone and re.match(r"\| *T\d+ *\|", line):
            row = dict(zip(header, cells(line)))
            ref = f"{milestone}/{row.get('Task', '?')}"
            if not {"Depends", "Status"} <= row.keys():
                problems.append(f"{ref}: row or header is missing Depends or Status")
                continue
            if ref in tasks:
                problems.append(f"{ref}: listed twice")
            deps, external = set(), set()
            found = re.findall(r"[\w./-]*\bT\d+\b", row["Depends"])
            for d in found:
                if re.fullmatch(r"T\d+", d):
                    deps.add(f"{milestone}/{d}")
                elif re.fullmatch(r"M\d+/T\d+", d):
                    deps.add(d)
                else:
                    external.add(d)
            if not found and row["Depends"].strip(" .").lower() not in {"none", "-", "—", ""}:
                problems.append(f"{ref}: cannot read Depends '{row['Depends']}'")
            tasks[ref] = {
                "milestone": milestone, "status": row["Status"], "deps": deps, "external": external,
                "files": set(re.findall(r"`([^`]+)`", row.get("Files", ""))),
            }
    return tasks, problems, graph, held


def overlap(a, b):
    """Paths two tasks share; a path ending in / covers everything under it."""
    return sorted({max(x, y, key=len) for x in a for y in b
                   if x == y or (x.endswith("/") and y.startswith(x)) or (y.endswith("/") and x.startswith(y))})


def analyse(text):
    """Return (problems, report lines)."""
    tasks, problems, graph, held = parse(text)
    if not tasks:
        return problems + ["no task tables found"], []
    for ref, t in tasks.items():
        if t["status"] not in STATUSES:
            problems.append(f"{ref}: unknown status '{t['status']}'")
        for d in sorted(t["deps"] - tasks.keys()):
            problems.append(f"{ref}: depends on {d}, which does not exist")
        waiting = [d for d in sorted(t["deps"] & tasks.keys()) if tasks[d]["status"] != "Done"]
        if t["status"] in {"Ready", "Done"} and waiting:
            problems.append(f"{ref}: is {t['status']} but waits for {', '.join(waiting)}")
        # An early start may run on a dependency that is still being verified, not on an unstarted one.
        unstarted = [d for d in waiting if tasks[d]["status"] not in STARTED]
        if t["status"] in {"In progress", "In review"} and unstarted:
            problems.append(f"{ref}: is {t['status']} but {', '.join(unstarted)} has not been built")
        if t["status"] == "Ready" and ref in held:
            problems.append(f"{ref}: is Ready but has an {held[ref]}")
    # Lookbehind skips references to other plans, such as Project/plan/M2/T1.
    drawn = set(re.findall(r"(?<![\w/-])M\d+/T\d+", graph))
    for ref in sorted(tasks.keys() - drawn):
        problems.append(f"{ref}: missing from the Graph line")
    for ref in sorted(drawn - tasks.keys()):
        problems.append(f"{ref}: in the Graph line but has no task row")

    sorter = TopologicalSorter({r: t["deps"] & tasks.keys() for r, t in tasks.items()})
    try:
        sorter.prepare()
    except CycleError as e:
        return problems + ["cycle: " + " → ".join(reversed(e.args[1]))], []
    waves = []
    while sorter.is_active():
        wave = sorter.get_ready()
        waves.append([r for r in tasks if r in wave])
        sorter.done(*wave)

    # Longest chain of tasks waiting behind each one: start the longest first.
    behind = {}
    for ref in reversed([r for w in waves for r in w]):
        behind[ref] = max((1 + behind[r] for r, t in tasks.items() if ref in t["deps"]), default=0)

    def names(status):
        return [r for r, t in tasks.items() if t["status"] == status]

    # Milestones are gated, so only the first unfinished one can offer work.
    current = next((t["milestone"] for t in tasks.values() if t["status"] != "Done"), None)
    ready, waits = [], []
    for ref, t in tasks.items():
        if t["status"] not in {"Draft", "Ready"}:
            continue
        reasons = [f"{d} ({tasks[d]['status']})" if d in tasks else d
                   for d in sorted(t["deps"]) if d not in tasks or tasks[d]["status"] != "Done"]
        reasons += [f"{x} (other plan)" for x in sorted(t["external"])]
        reasons += [held[ref]] if ref in held else []
        if not reasons and t["milestone"] != current:
            reasons = [f"{current} gate"]
        if reasons:
            waits.append(f"  {ref} ← {', '.join(reasons)}")
        else:
            ready.append(ref)
    ready.sort(key=lambda r: -behind[r])

    out = [f"done: {len(names('Done'))}/{len(tasks)}",
           "waves: " + " → ".join(w[0] if len(w) == 1 else f"({' ∥ '.join(w)})" for w in waves)]
    for status in ("In progress", "In review", "Blocked"):
        if names(status):
            out.append(f"{status.lower()}: {', '.join(names(status))}")
    out.append("ready: " + (", ".join(f"{r} ({behind[r]} deep behind it)" for r in ready) or "none"))
    for i, a in enumerate(ready):
        for b in ready[i + 1:]:
            shared = overlap(tasks[a]["files"], tasks[b]["files"])
            if shared:
                out.append(f"  not parallel: {a}, {b} share {', '.join(shared)}")
    if waits:
        out += ["waiting:"] + waits
    return problems, out


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with open(sys.argv[1], encoding="utf-8") as f:
        problems, report = analyse(f.read())
    print("\n".join(report + [f"PROBLEM {p}" for p in problems]))
    sys.exit(1 if problems else 0)

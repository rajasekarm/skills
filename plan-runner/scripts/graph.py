#!/usr/bin/env python3
"""Check a plan.md task graph and print what can run now.

Usage: python3 graph.py <plan.md>

The Depends column is the graph; Status is the state. Exit 1 means the graph is
broken (cycle, unknown task, wrong status) and must be fixed before running.
"""
import re
import sys
from graphlib import CycleError, TopologicalSorter
from pathlib import PurePosixPath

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


def depends(cell, milestone):
    """Split a Depends cell into (tasks here, tasks in other plans, text that is neither)."""
    deps, external, unread = set(), set(), []
    if re.match(r"(none\b|[-—]?\s*$)", cell, re.I):
        return deps, external, ""
    for part in re.split(r"[,;]|\band\b", cell):
        part = part.strip(" .`")
        if re.fullmatch(r"T\d+", part):
            deps.add(f"{milestone}/{part}")
        elif re.fullmatch(r"M\d+/T\d+", part):
            deps.add(part)
        elif re.fullmatch(r"[\w./-]+/M\d+/T\d+", part):
            external.add(part)
        elif part:
            unread.append(part)
    return deps, external, ", ".join(unread)


def parse(text):
    tasks, problems, graph, questions, held, accepted = {}, [], "", [], {}, set()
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
        elif section == "Open questions":
            if line.startswith("- "):
                questions.append(line)
            elif questions and line.strip():  # a wrapped bullet
                questions[-1] += " " + line.strip()
        elif section == "Progress":
            m = re.match(r"- \S+ (M\d+) (accepted\b|Demo passed\b.*auto-continued)", line)
            if m:
                accepted.add(m[1])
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
            deps, external, unread = depends(row["Depends"], milestone)
            if unread:
                problems.append(f"{ref}: cannot read '{unread}' in Depends")
            tasks[ref] = {
                "milestone": milestone, "status": row["Status"], "deps": deps, "external": external,
                "files": set(re.findall(r"`([^`]+)`", row.get("Files", ""))),
                "req": set(re.findall(r"\bR\d+\b", row.get("Req", ""))),
            }
    for q in questions:
        found = re.search(r"\bblocks\b(.*)", q)
        # "Proposed R9" is work for a later plan; it blocks nothing in this one.
        if not found or q.startswith("- Proposed "):
            continue
        refs = re.findall(r"(?<![\w/-])M\d+/T\d+", found[1])
        bare = re.findall(r"(?<![\w/-])T\d+", found[1])
        reqs = set(re.findall(r"\bR\d+\b", found[1]))
        if bare:
            problems.append(f"open question blocks {', '.join(bare)}: add the milestone, as in M1/{bare[0]}")
        elif not refs and reqs:
            refs = [r for r, t in tasks.items() if t["req"] & reqs]
        elif not refs and not re.match(r"\W*(none|nothing|no)\b", found[1]):
            problems.append(f"open question does not say which task it blocks: {q[2:70]}")
        held.update(dict.fromkeys(refs, "open question"))
    return tasks, problems, graph, held, accepted


def overlap(a, b):
    """Paths two tasks share; a directory covers everything under it."""
    shared = set()
    for x in map(PurePosixPath, a):
        for y in map(PurePosixPath, b):
            if x == y or x in y.parents or y in x.parents:
                shared.add(str(max(x, y, key=lambda p: len(p.parts))))
    return sorted(shared)


def milestone_gates(tasks):
    """Milestones each milestone builds on, directly or through others."""
    gates = {t["milestone"]: set() for t in tasks.values()}
    for t in tasks.values():
        gates[t["milestone"]] |= {tasks[d]["milestone"] for d in t["deps"] if d in tasks} - {t["milestone"]}
    for _ in gates:
        for m in gates:
            gates[m] = gates[m].union(*(gates[g] for g in gates[m]))
    return gates


def analyse(text):
    """Return (problems, report lines)."""
    tasks, problems, graph, held, accepted = parse(text)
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

    gates = milestone_gates(tasks)
    for m in sorted(m for m in gates if m in gates[m]):
        problems.append(f"{m}: its tasks and another milestone's depend on each other, so neither can finish first")
    # Work already started on top of a milestone means it was accepted, even in plans without that line.
    for t in tasks.values():
        if t["status"] in STARTED:
            accepted |= gates[t["milestone"]]
    unfinished = {t["milestone"] for t in tasks.values() if t["status"] != "Done"}
    ready, waits = [], []
    for ref, t in tasks.items():
        if t["status"] not in {"Draft", "Ready"}:
            continue
        reasons = [f"{d} ({tasks[d]['status']})" if d in tasks else d
                   for d in sorted(t["deps"]) if d not in tasks or tasks[d]["status"] != "Done"]
        # This script cannot see other plans: Ready is how the user says that work was accepted.
        if t["status"] == "Draft":
            reasons += [f"{x} (other plan; set Ready once accepted)" for x in sorted(t["external"])]
        reasons += [held[ref]] if ref in held else []
        if not reasons:
            reasons = [f"{g} is {'not finished' if g in unfinished else 'not accepted'}"
                       for g in sorted(gates[t["milestone"]]) if g in unfinished or g not in accepted]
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
    flying = names("In progress") + names("In review")
    for i, a in enumerate(flying + ready):
        for b in ready[max(0, i + 1 - len(flying)):]:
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

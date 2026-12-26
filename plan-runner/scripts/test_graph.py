"""Run: python3 plan-runner/scripts/test_graph.py"""
from graph import analyse

HEAD = "| Task | Do | Files | Depends | Verify | Status |\n| --- | --- | --- | --- | --- | --- |\n"


def plan(rows, graph="M1/T1 → (M1/T2 ∥ M1/T3) → M1/T4 → M2/T1", m2="M1/T4 | v | Draft", tail=""):
    body = "".join(f"| T{i} | do | `{f}` | {rest} |\n" for i, (f, rest) in enumerate(rows, 1))
    return f"# P\n\n## Graph\n\n{graph}\n\n## M1: one\n\n{HEAD}{body}\n## M2: two\n\n{HEAD}| T1 | do | `z` | {m2} |\n{tail}"


def rows(s1="Done", s2="Draft", s3="Draft", s4="Draft", f3="c", d1="None"):
    return [("a", f"{d1} | `x | y` | {s1}"), ("src/", f"T1 | v | {s2}"), (f3, f"T1 | v | {s3}"), ("d", f"T2, T3 | v | {s4}")]


def run(text):
    problems, out = analyse(text)
    return "\n".join(problems), "\n".join(out)


p, o = run(plan(rows()))
assert not p, p
assert "waves: M1/T1 → (M1/T2 ∥ M1/T3) → M1/T4 → M2/T1" in o
assert "ready: M1/T2 (2 deep behind it), M1/T3 (2 deep behind it)" in o
assert "not parallel" not in o
assert "not parallel: M1/T2, M1/T3 share src/b.ts" in run(plan(rows(f3="src/b.ts")))[1]

# A blocked branch holds only what depends on it.
p, o = run(plan(rows(s2="Blocked")))
assert not p and "ready: M1/T3" in o and "M1/T4 ← M1/T2 (Blocked), M1/T3 (Draft)" in o

# The next milestone waits for the gate even with no dependency on the first.
assert "M2/T1 ← M1 gate" in run(plan(rows(), m2="None | v | Draft"))[1]

# An open decision or question holds a task.
assert "M1/T3 ← open decision" in run(plan(rows()).replace("## M2:", "### M1/T3 notes\n\n- **Open:** x\n\n## M2:"))[1]
assert "M1/T2 ← open question" in run(plan(rows(), tail="\n## Open questions\n\n- x: blocks R1, M1/T2.\n"))[1]

# An early start on a dependency in review is allowed; on an unbuilt one it is not.
assert not run(plan(rows(s1="In review", s2="In progress")))[0]
assert "M1/T1 has not been built" in run(plan(rows(s1="Ready", s2="In progress")))[0]

assert "cycle: " in run(plan(rows(s1="Draft", d1="T4")))[0]
assert "M1/T9, which does not exist" in run(plan(rows(s1="Draft", d1="T9")))[0]
assert "M1/T4: is Ready but waits for M1/T2, M1/T3" in run(plan(rows(s4="Ready")))[0]
assert "M2/T1: missing from the Graph line" in run(plan(rows(), graph="M1/T1 → (M1/T2 ∥ M1/T3) → M1/T4"))[0]
assert "cannot read Depends 'the API'" in run(plan(rows(s1="Draft", d1="the API")))[0]
print("ok")

---
name: plan-runner
description: "Execute a plan.md written by plan-writer: the main agent coordinates, a coder agent (or a Workflow for parallel tasks) implements each task, a verifier agent checks it, and the coordinator accepts only command-and-output evidence and updates the plan one task at a time. Pass `auto` to run every milestone unattended on a plan branch, stopping only on blockers. Use when the user gives a plan path and asks to run, execute, or continue it."
metadata:
  short-description: Coordinate subagents to execute a plan.md
---

# Plan Runner

You are the coordinator. The `coder` agent implements each task and the `verifier` agent runs its check; you choose the work, brief them, judge the verifier's evidence, and keep `plan.md` truthful. You never implement a task yourself, and no subagent edits `plan.md`.

The agents are installed by this repo's `install.sh` (Claude Code: `coder`, `verifier`; Codex: same names). If one is not installed, use a general subagent with the same brief and the agent's instructions from `agents/<name>/`.

## Principles

- think before coding: ask when unsure, don't silently pick one interpretation and run with it
- simplicity first: minimum code, any overengineering shows at a glance
- surgical edits: only touch what's required, don't fix up neighboring code on the way by
- goal-driven: translate fuzzy instructions into verifiable targets before starting

## Input

`/plan-runner <path-to-plan.md> [scope] [auto]` (Codex: `$plan-runner …`). Scope is optional: `M1` runs one milestone, `M1/T2` runs one task. `auto` runs the scope unattended; see [Auto mode](#auto-mode).

- No path: in auto mode, stop and ask for one. Otherwise find `docs/plans/*/plan.md` files with unfinished tasks. One match: name it and ask to confirm. Several: list and ask. None: say so and stop.
- Before starting, run the [graph check](#graph-check) and check the plan has a Graph, `## Mn:` milestones, and task tables with `Task | Do | Req | Files | Depends | Verify | Status`; that the scope exists; and that at least one task in scope is In progress or listed as `ready`, or a finished milestone still waits for its [gate](#loop) (`M1 is not accepted`): then start at that gate. Otherwise report exactly why (for example "M1/T2 is Draft: open question on timezone") and stop.
- Ask once at the start whether you may commit, push, and open PRs: one commit per verified task, one draft PR per milestone (see [Branches, commits, and PRs](#branches-commits-and-prs)). Without that permission, run serially on the current branch and leave changes uncommitted. In auto mode, `auto` is that permission: do not ask.

## Graph check

The plan is a graph: tasks are nodes, **Depends** is the edges, **Status** is the state. Do not work out what is ready by eye. Run this skill's script:

```bash
python3 <this skill's folder>/scripts/graph.py <path-to-plan.md>
```

It prints the waves, what is `ready` (longest chain behind it first), which ready tasks share files with each other or with a task in flight, and what each `waiting` task waits for. A `PROBLEM` line means the graph is broken: a cycle, an unknown dependency, a wrong Status, or a Graph line that misses a task. Before the first task, report problems and stop. If one appears mid-run, your last edit caused it: fix that edit first. Without Python 3.9+, make the same checks by hand and say so.

## Loop

Repeat until `ready` has nothing left in scope and nothing is in flight, the scope is finished, or you must stop:

1. **Pick.** Re-read `plan.md` and run the graph check. Take tasks in scope from `ready`, in the order it prints (it includes `Draft` tasks that nothing holds any more). Work in one milestone at a time: if `ready` spans several independent milestones, take the earliest one in scope that still has ready work. Resume tasks left In progress first: inspect their existing changes and keep useful work; never start a duplicate.
   - **Early start:** a task whose only unmet dependencies are `In review` (code written, being verified) may also start, in an isolated git worktree with those dependencies' uncommitted diff applied as a patch. It never uses the main working tree, the user's dev server, or live data: it tests on its own port with a copy of any database, and returns its own changes as a patch. Log it in Progress as `started early on <dep>'s patch`.
2. **Choose the mode** for this batch of Ready tasks in the current milestone:
   - **Subagent** (default): one task at a time with the `coder` agent, in the main working tree.
   - **Workflow**: only when two or more Ready tasks have disjoint Files (no `not parallel` line for them) and no shared migration, contract, or service, commits are allowed, and the Workflow tool is available. Follow [workflow mode](references/workflow.md). If the user asked for serial, never use it.
   - **Parallel by default:** while a verifier runs, start the next Ready or early-start task instead of waiting, unless the user asked for serial or a `not parallel` line pairs it with a task in flight. The main working tree holds one task at a time, so this next task runs in its own git worktree and returns a patch, applied only after the task before it is committed or blocked. Without commit permission, wait instead.
3. **Mark In progress.** Edit those rows' Status before dispatching.
   - **Red first for bugs.** If a task's requirement is a bug (its Verify includes the failing reproduction), run that reproduction before dispatching and record that it fails. If it already passes, [block the task](#blocked-tasks): the bug is not reproduced, so a fix cannot be verified.
4. **Dispatch** with the brief below.
5. **Verify each task, one at a time,** in Graph order:
   - Set Status to `In review`.
   - Send it to the `verifier` with the [verifier brief](#verifier-brief). It runs Verify, scoped as in [Focused tests](#focused-tests), and reviews the diff.
   - Accept only evidence: `VERDICT: PASS`, a `COMMAND` that is the task's Verify (or its focused equivalent), and `OUTPUT` that itself shows the pass. A PASS without matching command and output is a FAIL. Check `git status --short -uall` yourself to confirm the scope it reported (`git diff` alone misses new files). Your own `plan.md` edits are not a scope problem.
   - For a bug task, the reproduction that failed before dispatch must now pass (red, then green).
   - **Pass:** record it in `plan.md` (see Updating the plan), then commit and push if allowed (see [Branches, commits, and PRs](#branches-commits-and-prs)). Only then move to the next task.
   - **Fail:** run the [fix loop](#fix-loop).
   - **Early-started tasks** are applied onto the main working tree and verified only after their dependencies are Done and committed. If a dependency changed in its fix round, re-apply the patch and recheck before verifying. If a dependency becomes `Blocked`, set the early-started task back to `Draft` and discard its worktree.
6. **Go back to 1.** Finishing or blocking a task changes the graph, so check it again before picking.
7. **Milestone gate.** When every task in the milestone is Done, run its **Demo** yourself, record the result, and update the milestone PR (Demo pass: mark it ready). Stop and ask the user to accept the milestone by reviewing that PR. Continue to the next milestone only after they accept and say to continue: then add `- YYYY-MM-DD M<n> accepted` to Progress, which is what lets the graph check offer the next milestone. If every task is Done on a resumed run but that line is missing, start here. Demo fails: [reopen](#reopening-a-done-task) the task that caused it as `Blocked` with the output, and stop. In auto mode, follow [Auto mode](#auto-mode) instead.

Never guess when a task needs an open decision, a subagent reports a blocker, Verify cannot run in this environment, or a change would exceed the task's scope. [Block that task](#blocked-tasks) and carry on with the rest of the graph. A failing check reported by the `coder` is not a blocker by itself: send it to the `verifier` like any other result, and a FAIL is attempt 1 of the fix loop. Block at once only when that failure needs a decision or files outside the task.

### Fix loop

A task gets at most 4 attempts: the first one and 3 fixes. After each failed Verify:

1. Add a Progress line: `- YYYY-MM-DD M1/T2 attempt <n> failed — <command> → <the error>`; the first try is attempt 1. The count lives in the plan, so a resumed run continues it instead of starting over. After attempt 4, block the task.
2. Set the task back to `In progress` and send the `coder` the verifier's full report plus what each earlier attempt tried and why it failed. Ask for the cause of the failure before the change, never a weaker test or check.
3. Verify again with the `verifier`. Pass: continue as a normal pass.

Leave the loop early and block the task when an attempt fails with the same error as the attempt before (same check, same reason: it is not converging; a new value or a later line counts as progress), or the fix needs a decision or files outside the task. A Verify or test that is itself wrong (it contradicts the requirement or itself) is such a decision: the user corrects it, not the `coder`.

### Blocked tasks

A blocked task holds only the tasks that depend on it, not the run.

1. **Clear the working tree.** With commit permission, save the attempt: `git switch -c plan/<slug>-blocked/m1-t2` (add `-2`, `-3`, … if that branch exists from an earlier block), commit only that task's files (never `plan.md`) as `M1/T2 - blocked: <reason>`, and switch back. Do not push it. Delete caches that running the checks created (such as `__pycache__`). If other uncommitted changes remain besides `plan.md`, stop and report them. Without commit permission, leave the changes in place and stop the run here: the next task would mix with them. A task blocked before any change needs none of this.
2. **Record it.** Set `Blocked` and add a Progress line with the reason, the missing input (for a loop that did not converge: what you would try next), and the branch holding the attempt. The question goes here, not in Open questions. With commit permission, commit `plan.md` alone as `Plan: M1/T2 blocked` so the record survives. This commit does not open the milestone PR; the first verified task does.
3. **Continue** at step 1 of the loop with tasks that do not depend on it. The milestone cannot pass its gate, so do not run its Demo or start a milestone that builds on it.
4. **When `ready` is empty,** stop and report every blocked task together: its last error or question, what each attempt tried, and which tasks it holds.
5. **Resume later.** Once the user supplies the missing input, set the task back to `Ready`, add a Progress line `- YYYY-MM-DD M1/T2 unblocked — <input>`, and give the `coder` the saved branch as reference. Attempts count from 1 again after that line.

### Reopening a Done task

When a Done task turns out to be wrong (its milestone's Demo failed), everything verified on top of it is in doubt:

1. Set the task to `Blocked`, and every Done task that depends on it, directly or through others, back to `Draft`. Leave their commits in place.
2. Add a Progress line for each: `- YYYY-MM-DD M1/T3 reopened — M1/T2 failed the Demo: <output>`.
3. When a reopened dependent becomes ready again, send it straight to the `verifier`. Dispatch the `coder` only if that fails.

Work found mid-run (a new bug, a missing case, a needed change outside the task's Files) is never done in this run. Add it to `## Open questions` as `Proposed R<n>: <testable behavior> (found during M1/T2)` and continue if the current task does not depend on it; otherwise stop. The next plan-writer pass turns it into a requirement and tasks.

## Branches, commits, and PRs

Only with commit permission. One branch and one PR per milestone, stacked; one commit per task.

1. **Branch.** Before a milestone's first task, work on `plan/<slug>/m<n>` (`<slug>` is the plan's folder name in `docs/plans/<slug>/plan.md`). M1 branches from the current branch (the base). Each later milestone branches from the previous milestone's branch, unless that PR is already merged or that branch was never created: then from the updated base. If the branch exists, switch to it and resume. If the working tree has uncommitted changes that are not In progress work from this plan, stop and report them; never stash or discard them.
2. **Commit.** After recording a verified task, stage only its Files and `plan.md`, and commit:
   ```
   M1/T2 - <the task's Do text>

   Req: <the task's Req column>
   Verify: <the command you actually ran> → <observed result>
   ```
   Then push the branch (`git push -u origin plan/<slug>/m<n>`).
3. **Draft PR at the first commit.** After a milestone's first task commit, open it with `gh pr create --draft --head plan/<slug>/m<n> --base <M1: the base; later: the previous milestone's branch, or the base if that PR is merged> --title "<plan title> — M<n>: <milestone heading>" --body-file <file>`. Add `- YYYY-MM-DD M<n> branch plan/<slug>/m<n> → <base>, PR <url>` to Progress, in the next commit. After every later task, push and refresh the body with `gh pr edit --body-file`.
4. **Gate.** Record the Demo result in Progress, commit it alone as `M<n> - Demo <passed|failed>`, push, and refresh the body. Pass: `gh pr ready`. Fail: leave it draft.
5. **No remote or `gh` fails:** keep committing locally, add the failure to Progress, and report it in Finish. Never force-push, merge, or deploy.

PR body (outcome first; write it from `plan.md`, never from memory):

```markdown
## Outcome
<The milestone heading, if it states what users or callers can now do. Otherwise one sentence on what this milestone builds, from the Goal and its tasks.> Part of: <plan Goal>.

## Requirements
- R1: <full text>
  - <case> → <expected>

## Tasks
- [x] M1/T1 - <Do> — `<Verify run>` → <result> (<short sha>)
- [ ] M1/T2 - <Do>

## Demo
<command> → <observed result>, or "Not run yet".

Plan: `docs/plans/<slug>/plan.md`. Stacked on: <base branch>.
```

## Auto mode

`auto` means the user planned deeply and will review at the end, not during the run. Nobody is watching, so never wait on a question: where the loop says ask, stop and report instead.

1. **Branches and PRs** as in [Branches, commits, and PRs](#branches-commits-and-prs).
2. **Milestone gate.** Run the Demo yourself and record the result in Progress. Pass: add `- YYYY-MM-DD Mn Demo passed — <command> → <result>; auto-continued, awaiting user acceptance`, mark the PR ready, and continue to the next milestone. Fail: [reopen](#reopening-a-done-task) the task that caused it, and stop.
3. **Blocks are unchanged.** An open decision, a fix loop that ends without a pass, a Verify that cannot run, or a change beyond a task's scope blocks that task, and the run ends when nothing else is ready.
4. **Limits.** Never merge or deploy. Leave `## Done when` boxes that need user acceptance unticked.
5. **Report.** In the Finish report, also give the milestones that passed their Demo and await acceptance, with their PR links.

## Coder brief

Each agent knows only what you send. Send the `coder`:

- The plan path, task reference (`M1/T2`), its table row, and its notes.
- The full text and listed cases of every requirement in the task's Req column. The change must satisfy them; the Verify shows it.
- The plan's Goal, Context, and Decisions, plus accepted outputs of its dependencies (commit or files).
- The files it may change. "Do not edit plan.md. Do not commit (unless told to in workflow mode). Do not change unrelated code. Write the minimum code that satisfies the requirements; no abstractions or extras they do not need. If something is unclear or you find work outside this task, stop and report it instead of guessing."
- "Run only the tests for the files you changed, never the whole suite, in a single non-watch run. Run the Verify check the same way and return: files changed, the exact commands and output, and any blocker or assumption."

## Verifier brief

Send the `verifier`: the task reference and its table row (Files, Req, Verify), the full text and cases of each requirement in Req, the commit or ref the task started from, and the focused Verify command to run (see [Focused tests](#focused-tests)). For a bug task, include the reproduction that failed before dispatch. Say that `plan.md` changes are yours and out of its review. Without commit permission, also list the files earlier tasks left uncommitted (`git status --short -uall` before you dispatched this task), so it does not count them against this one.

## Focused tests

Run tests for the change, not the whole suite. Full suites are slow, and stray runners keep running after an agent stops.

1. **Scope from the diff.** Take the changed files (`git diff --name-only` against the task's starting point, plus new files from `git status --short -uall`) and run only their tests:
   - Spec files the task changed or added, plus specs that sit beside or import the changed source files.
   - Use the runner's own targeting when it has one: `jest <paths>` or `jest --findRelatedTests <changed files>`, `vitest run <paths>` or `vitest related <changed files>`, `pytest <test files or path::test>`, `go test ./<changed packages>`, `cargo test -p <crate> <filter>`.
   - Use the project's own script and config (for example `npm test -- <paths>`), so setup and environment match.
2. **Narrow a broad Verify.** If a task's Verify is the whole suite (`npm test`, `pytest`, `go test ./...`), run the focused equivalent instead and record the command you actually ran in the Progress line. Run a full suite only when the plan's Verify or Demo explicitly says "full suite", or the user asks.
3. **No focused tests found.** Do not fall back to the full suite. Say so, run the task's other checks (type check, lint, or the manual action in Verify) on the changed files, and report the missing coverage in the Progress line.
4. **One clean run.** No watch mode (`--watch`, `--watchAll`, `vitest` without `run`); pass the CI flag the runner needs (`CI=1`, `--runInBand` for Jest when parallel workers hang). Run tests in the foreground. If a run hangs or is interrupted, stop its processes before continuing, and never leave a test runner behind when you stop.

## Updating the plan

Update `plan.md` immediately after each task is verified, one edit per task, never batched at the end:

1. Set that row's Status to `Done`.
2. Append one line to `## Progress` (create it before the end of the file if missing; replace `- Not started`): `- YYYY-MM-DD M1/T2 Done — <Verify command> → <observed result> (<"committed" or "uncommitted">)`. This edit goes into the task's own commit, so the sha is in `git log`, not here.
3. Tick a requirement's `## Done when` box (`R2`) only when every task whose Req lists R2 is Done and the Demo of each milestone containing those tasks has passed and been accepted by the user. A Demo that passed in auto mode is not acceptance.
4. Run the graph check: a dependent becomes Ready only now, after its dependency is Done. Set `Ready` on the tasks it lists as `ready`.

Blocked tasks get a Progress line with the reason and the missing input. Never mark Done from source inspection, the coder's claim, a verifier PASS without its command and raw output, or a check that did not run.

## Finish

Report: tasks Done (with their Progress lines), the Demo result, tasks Blocked or still Draft and why, commits made, PR links and whether each is draft or ready, and the next step. Implementation, verification, acceptance, merge, and deployment are separate facts; state which actually happened. Running a plan grants no permission to merge or deploy.

For handing tasks to another machine, read the writer's worker handoff reference if installed (`plan-writer/references/worker-handoff.md`).

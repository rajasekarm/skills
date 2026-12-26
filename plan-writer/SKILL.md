---
name: plan-writer
description: "Turn any input (a discussion, bug report, ticket, Slack message, or feature idea) into numbered requirements, clarify every ambiguous case with the user, then write one focused plan.md whose milestones and verifiable tasks each satisfy a requirement, grounded in repository evidence. Use when a requirement or bug arrives, or to plan a feature, refactor, or project for people or coding agents. Produces planning documents only; execution is plan-runner."
metadata:
  short-description: Requirements, clarification, then one plan.md with milestones, task graph, and checks
---

# Plan Writer

Turn whatever arrived (a discussion, a bug, a ticket, a Slack message) into requirements, clarify them with the user, then write one `plan.md` that a person can review and a coding agent can execute task by task. The plan holds the requirements, the dependency graph, the decisions an agent cannot safely make alone, and how to verify each step. Ordinary coding choices stay with the implementer.

The rule: **every input becomes requirements, and every task satisfies at least one requirement.** A task that serves no requirement is cut; a requirement no task satisfies is a gap.

## Principles

- think before coding: ask when unsure, don't silently pick one interpretation and run with it
- question first: name the underlying problem and check whether the capability already exists; if no change is needed, say so and stop
- delete before adding: prefer a fix that removes code, dependencies, or abstractions; never delete unrelated code without approval
- simplicity first: minimum code, any overengineering shows at a glance
- surgical edits: only touch what's required, don't fix up neighboring code on the way by
- goal-driven: translate fuzzy instructions into verifiable targets before starting

## Before writing

- Read the request, repository instructions, existing plans, and the relevant code. Inspect the working tree without cleaning or resetting it.
- Separate what exists (cite `file:line`), what the user asked for, what you propose, and what you assume. Never invent paths, signatures, commands, targets, or passed checks.
- Planning only: do not implement, prototype, or run the future feature to validate the plan. Planning adds no permission to commit, push, or deploy.

## Requirements first

1. **Capture the input.** Quote it exactly, with its source (Slack, ticket, meeting, bug report) and who asked, if known. If there is no input text, ask for it and do nothing else. Do not paraphrase yet; paraphrasing early hides ambiguity.
2. **Write user stories.** Number them `R1`, `R2`, … Each is one short user story: "As a <who>, I want <what>, so that <why>." ("R2: As a recruiter, I want to advance an outbound candidate from the dossier, so that my team sees they moved forward.") Under it, list its acceptance cases as "<user does X> → <user sees Y>" ("confirm Advance → **Advanced** badge shows, and stays after reload"; "save fails → dialog stays open with an error, no badge"). Write it like a PM: plain words a stakeholder reads in seconds, the product's own screen, button, and message names. No file references, paths, APIs, collections, enums, component names, or evidence tags in a story or its cases; code facts go in Context and task notes. One story per behavior; split one that needs "and also". A story with no screen (a job, an API consumer) names that actor and what it receives. A bug becomes a story for the correct behavior plus the case that fails today ("export an empty list → header-only CSV; today: 500"). Anything the input left unsettled becomes a question.
3. **Start the file now.** Write `plan.md` (see [The file](#the-file) for where) with only Goal, Context, Requirements, Open questions (each unresolved point as it is found), and Progress `- Not started`. No milestones or task tables yet: a file without them is a draft that the plan panel shows as Planning and plan-runner refuses to run. Keep it current through the next steps: add cases and Confirmed/Assumed tags as you find them, and when the user answers a question, move it to Decisions (`D1: … because …`) and update the requirement it changes.
4. **Ground them in code.** Read the models, validations, handlers, permission checks, jobs, flags, and tests the requirement touches. Tag each fact **Confirmed** (`file:line`) or **Assumed**, and keep those facts out of the stories: put what already works in Context, the code a task builds on in its notes (Reuse), and any Assumed point that changes behavior in Open questions. A conflict between a story and the code becomes a question. Send the reading to the `code-explorer` agent (Codex: `code_explorer`), one per independent area, in parallel, each with the requirements it covers; if it is not installed, use a general read-only subagent with the same brief. You stay the architect: spot-check each Confirmed citation the plan relies on before writing it in, and keep all questions to the user with you.
5. **Find the cases.** For a non-trivial requirement, work through [the cases checklist](references/cases.md) (happy and alternate paths, negative and error, data, non-functional). For a small, clear one, the main case and its failure case are enough. Mark each case's expected behavior, or `?` if unknown.
6. **Confirm the stories with the user before writing the plan.** Show the stories and their cases exactly as they will appear in the plan, plus every `?`, every Assumed point that changes behavior, and every conflict, in one message, in plain words (no file references). Ask scope and data-model questions first, as few rounds as possible, each with two or three options and a recommendation. Do not write milestones or tasks until the user confirms the stories. If only the requester can answer, mark it **Open (requester)**, write it so it can be pasted back to them, and keep the tasks it blocks Draft. Never invent an answer.

## The file

Use the existing plan directory, or `docs/plans/<plan-slug>/plan.md`. Follow [the template](assets/plan.md). After clarification, complete the draft from step 3 into the full file. Sections, in order:

1. **Goal** — one sentence: what a user can do when this is finished.
2. **Context** — 3–5 lines: the input quoted with its source (the relevant part if it is long; a link alone is not enough, since implementers may not be able to open it), what already works (cited), what is out of scope.
3. **Requirements** — the confirmed user stories, `R1: As a <who>, I want <what>, so that <why>`, with acceptance cases indented below as "user does X → sees Y". No file references or tags: written for a PM, not for the code.
4. **Graph** — one line covering every task, e.g. `M1/T1 → (M1/T2 ∥ M1/T3) → M2/T1`. `→` means "waits for", `∥` means "can run in parallel". Below it, keep the template's `**Verification:**` line as written: it tells readers how tasks are checked, and the rules themselves stay in `plan-runner`.
5. **Milestones** — `## M1: <outcome>`, each with a `**Demo:**` line and one task table. Optional `### M1/T2 notes` below the table.
6. **Done when** — one checkbox per requirement (`R1 …`), plus milestone demos accepted.
7. **Decisions** — choices already made, including the user's answers from clarification (`D1: … because …`). Omit if empty.
8. **Open questions** — each with the requirements and tasks it blocks, tasks written in full (`blocks R2, M1/T2`). Write `None` if none.
9. **Progress** — write `- Not started`. `plan-runner` appends one verified line per finished task.

No PRD, separate milestone file, per-task files, YAML frontmatter, or agent-only copy.

## Milestones

A milestone is an outcome someone can demonstrate, not a phase. The `**Demo:**` line is its acceptance: a concrete command or action and what should be observed. Later milestones are gated: their tasks stay Draft until the milestone they depend on is accepted. At most 5 milestones; detail the next one fully and keep later ones short and Draft. Describe already-built behavior in Context; do not create tasks to rebuild it.

## Tasks

One table per milestone with exactly these columns:

`Task | Do | Req | Files | Depends | Verify | Status`

- **Task** — `T1`, `T2`, restarting in each milestone. Elsewhere refer to it as `M1/T2`.
- **Do** — one line, one reviewable outcome (about one PR). At most 7 tasks per milestone; split larger work into another plan.
- **Req** — the requirement IDs this task satisfies (`R1, R3`). Never empty.
- **Files** — existing paths to change, or proposed ones marked `(new)`.
- **Depends** — `None`, or comma-separated `T1` / `M1/T1`. Every real input must trace to a producing task or to existing code. Never drop a real edge to make work look parallel; never add a fake one.
- **Verify** — a concrete check that shows the task's requirements hold: a command plus expected output, or an action plus observation. Include the relevant failure case. Not "works correctly". For a bug requirement, the Verify includes the reproduction that fails today and must pass after the fix; plan-runner runs it before and after (red, then green). Test commands are focused on the task's files, using the project's runner and its targeting (`npm test -- src/routes/summary.spec.ts`, `pytest tests/test_summary.py::test_empty`, `go test ./internal/summary`), never the whole suite (`npm test`, `pytest`, `go test ./...`). If the task needs a full-suite run, write "full suite" explicitly, usually only in a milestone Demo. If a task has no tests to target, make adding them part of the task or use a type check, lint, or manual action instead.
- **Status** — `Draft`, `Ready`, `In progress`, `In review`, `Done`, or `Blocked`. Status means readiness now: a task is Ready only when every dependency is Done and it has no open decision.

## Notes: implementation details that belong in the plan

Add `### M1/T2 notes` only when a task needs it, at most about 8 lines. Each line is one of:

- **Contract** — formats, fields, interfaces other tasks rely on.
- **Approach** — the chosen algorithm, data structure, or design, with the reason, when it affects correctness or integration.
- **Reuse** — existing code to build on, cited `file:line`.
- **Constraints** — compatibility, no new dependencies, data or permission rules.
- **Edge cases** — the specific cases that must work.
- **Open** — an unresolved decision; the task stays Draft.

Leave out step-by-step code changes, names, and internal structure. If notes outgrow 8 lines, split the task or add a design task first.

## Review before delivering

- Each requirement is a user story the user confirmed, readable by a PM who has never seen the code: no file references, API, collection, or enum names, no Confirmed/Assumed tags. Rewrite any that fail and confirm again.
- Every task has a Req; every requirement is satisfied by at least one task whose Verify checks it.
- Every task appears in the Graph line, and the Graph matches the Depends column.
- Dependencies exist, have no cycles, and include every input each task needs. If `plan-runner` is installed next to this skill, run `python3 <plan-runner folder>/scripts/graph.py <plan.md>` and fix every `PROBLEM` line; it also checks the Graph line and Status. It cannot see a missing or fake edge, so check those yourself.
- The waves it prints are as wide as the work allows: a task that waits without needing an input from its dependency has a fake edge.
- No Ready task has an unfinished dependency or open decision.
- Every Verify is concrete; no check is reported as passed unless it was observed.
- Every test command in Verify targets the task's files; a full suite appears only where it says "full suite".
- Links and `file:line` citations (in Context and notes) resolve.

Return the plan path, the requirements, the next Ready task, the open questions to send to the requester, and the checks you performed. Stop after planning. To execute the plan, the user runs `plan-runner` with the plan path.

When updating an existing plan, keep existing IDs and decisions meaning what they meant; add new IDs instead of reusing old ones. For handing work to another agent or machine, read [worker handoff](references/worker-handoff.md). For several projects or plans, read [multi-project planning](references/multi-project.md). For installation, read [installation](references/installation.md).

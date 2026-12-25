---
name: engineering-principles
description: "Plan a code change by working through five principles in strict order: question the requirement, delete unnecessary complexity, simplify, accelerate feedback, then automate. Returns a short change brief with the smallest correct change, its checks, and its risks, or a finding that no change is needed. Use before a feature, fix, or refactor, or when asked to apply the engineering principles to a change. Not for a full plan.md with milestones and tasks (use plan-writer), for cutting down an existing product or plan (use product-judgment), or for choosing between architectures (use engineering-judgment)."
---

# Engineering Principles

Plan one code change by taking these steps **in order**. Do not simplify something that should be deleted, or automate something that should not exist. If a later step disproves an earlier answer, go back to that step.

Plan only. Do not edit code until the user approves the brief.

## 1. Question requirements

- Name the underlying problem: who hits it, and what happens today. A request often names a solution; find the problem behind it.
- Challenge each assumption that has no evidence. Verify it in the code, or mark it **Assumed**.
- Search the repository for the capability before planning to add it. Cite what you find as `file:line`.

**Stop here** if the capability already exists or the problem is not real. Say so with the evidence. If the answer to a question would change the plan, ask the user before going on.

## 2. Delete unnecessary complexity

- Look for redundant code, dependencies, and abstractions in the path this change touches.
- Prefer a fix that removes something over one that adds something.
- Check callers, tests, and git history before proposing a deletion. If the reason something exists is unknown, ask.
- Never delete unrelated code without approval. List it separately.

## 3. Simplify

- Choose the smallest change that is correct. For a bug, fix the shared cause, not each symptom.
- Reuse the patterns and helpers already in the repository.
- Add no abstraction for a future need and no optimization without a measurement.
- Keep input validation, security, data-loss protection, and accessibility.

## 4. Accelerate

- Find the fastest check that would fail if the change is wrong. Run it first, then the broader validation.
- For a bug, that check reproduces the failure before the fix.
- Split the work so each piece can be reviewed and reverted on its own.

## 5. Automate

- Suggest automation only for a workflow that recurs and already works by hand. Name where it has recurred.
- Choose the lightest form: a script, then a tool or skill.
- Usually the answer is "nothing to automate". Say that and move on. Building the automation is a separate change that needs approval.

## Return the brief

Keep it proportionate: a few lines for a small fix. Leave out empty sections, except **Risks and assumptions**.

```markdown
**Problem:** <who hits what today, with evidence>
**Already exists:** <what was found, file:line, or "nothing found" and where you looked>
**Delete:** <what goes, and why it is safe>
**Change:** <the smallest correct change, and the files it touches>
**Added complexity:** <each new abstraction or dependency, and why it is needed>
**Checks:** <targeted check first, then broader validation>
**Automate:** <the recurring workflow and where it recurred>
**Risks and assumptions:** <what could break, and what is still unverified>
**Needs approval:** <unrelated deletions, open decisions>
```

## Before calling the change done

If you go on to implement the approved change, confirm each point with evidence:

- [ ] Every requirement is satisfied.
- [ ] Existing behavior is preserved where required.
- [ ] Any added complexity is justified.
- [ ] Tests passed: give the commands and results. Report any that failed or were not run.
- [ ] Risks and assumptions are documented.

---
name: simplify-first
description: "Find what to remove, merge, default, or postpone in an existing product, feature, or written plan: low-value features, extra steps and settings, duplicate concepts, and the machinery that exists only to support them. Returns ranked cuts with evidence, what is lost, and how to reverse each. Use when a product or plan feels bloated, has too many options or steps, or when asked what can be removed. Not for deciding whether a new feature is worth building (use product-judgment), for a code-only cleanup of a diff, or for rethinking an architecture from its constraints (use first-principles)."
---

# Simplify First

Every feature, setting, and layer charges rent: users must understand it and someone must maintain it. Find the ones not paying. The goal is less to understand, not fewer lines.

Recommend only. Do not delete anything until the user picks a cut.

## 1. Name the core

Write the one outcome this product, feature, or plan exists to deliver, and the shortest path to it. Everything off that path has to justify itself. If the core is unclear, ask; you cannot cut safely without it.

## 2. List the parts

Walk the product, the code, or the plan. Look for:

- **Features** nobody asks about, or that serve a past need.
- **Steps and screens** that collect or confirm what the system already knows.
- **Settings** that nearly everyone leaves alone, or that avoid a decision the product should make.
- **Concepts** that overlap: two names for one thing, or two ways to do one thing.
- **Sources of truth** that can disagree.
- **Machinery** (services, abstractions, flags, dependencies) with one user or no remaining reason.
- **Planned work** that could wait without hurting the core.

## 3. Find out why each one exists

Before proposing a cut, check callers, tests, git history, docs, and tickets. Many odd-looking parts guard against a real failure. If you cannot find the reason, write "reason unknown" and say who would know. It is a question, not a cut.

Tag the evidence:

- **Confirmed:** unused, duplicated, or obsolete, with a source.
- **Likely:** inferred. Name the check, usually a usage count.

Code cannot show that a feature is unused by people. Never claim low usage without data.

Never offer as simplification: input validation, security, data-loss protection, accessibility, or error recovery. Suggest a simpler way to provide them if there is one.

## 4. Choose the lightest cut

Prefer, in order: **remove** it, **default** it (decide for the user), **merge** it with its duplicate, **hide** it from the main path, **postpone** it. Hiding keeps the maintenance cost, so say so when you suggest it.

Check that the complexity really goes away. Moving it to the user, another team, or a config file is not simplification.

## 5. Return the cuts

```markdown
## Core
<the outcome, and the shortest path to it>

## Cuts
### 1. <Remove/Default/Merge/Hide/Postpone>: <what>
- **Evidence:** <Confirmed/Likely, with source>
- **Gain:** <what users no longer face, and what no longer needs maintaining>
- **Lost:** <who is affected, and their alternative>
- **Undo:** <easy / hard, and why; data or contracts affected>

## Leave alone
<parts that look removable but earn their place, and why>

## Ask first
<parts whose reason is unknown, and who would know>

## Start with
<the cut with the best gain for its risk, and the first safe step>
```

Rank by gain against risk and keep at most seven. For anything that stores user data or has outside callers, the first step is a usage check or a deprecation, not deletion.

If it is already about as simple as its job allows, say so.

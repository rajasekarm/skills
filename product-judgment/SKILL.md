---
name: product-judgment
description: "Decide what is worth having in a product. Three modes: find the real problem behind a vague request or one that arrives as a solution ('add a dashboard'); decide whether a proposed feature is worth building and at what size; or find what to remove, merge, default, or postpone in an existing product, feature, or written plan. Returns a problem brief, a clear call with scope, or ranked cuts, each backed by evidence. Use when asked what problem something solves, 'should we build this?', what belongs in v1, how to prioritize a feature list, or what can be removed from something bloated. Not for finding what a team should work on next (use opportunity-discovery), choosing a technical approach or rethinking an architecture (use engineering-judgment), planning one code change (use engineering-principles), or writing requirements and tasks (use plan-writer). Skip it for bug fixes and small, clear changes."
---

# Product Judgment

Decide what deserves to exist. The user owns the final decision; you owe them a clear recommendation, honest evidence, and the strongest reason against it.

## Pick the mode

| The user has | Mode |
|---|---|
| A vague request, or a solution with no clear problem | [Frame the problem](#frame-the-problem) |
| A clear problem and a proposal, or a list to prioritize | [Make the call](#make-the-call) |
| Something that exists, or a written plan, that feels bloated | [Find the cuts](#find-the-cuts) |

Run only the mode asked for. If a proposal's problem cannot be stated from what is known, frame the problem first, then ask before moving on to the call.

## Rules for every mode

- **Output goes in chat.** Do not write code, plan tasks, design screens, or delete anything.
- **Read before asking.** Look at the product, code, docs, tickets, and support notes first. Then ask at most three questions, in one message, only where the answer would change the result.
- **Tag every claim.** **Confirmed** has a source you can cite (`file:line`, ticket, metric, the user's direct experience). **Assumed** is plausible but not shown; name the check that would settle it.
- **Code shows what the product does, not what users need or use.** Never invent personas, quotes, or numbers, and never claim low usage without data.
- **Never cut** input validation, security, data-loss protection, basic accessibility, or error recovery. Suggest a simpler way to provide them if there is one.

## Frame the problem

If the user, problem, and outcome are already clear, say so in one line, restate them, and stop.

1. **Sort the request.** Quote it, then separate the **problem** (what goes wrong for someone), the **solution** (something to build), and the **constraints** (deadline, contract, platform). For a solution, ask what would be different for the user if it existed.
2. **Find what people do today**, including workarounds. The workaround is the real competitor, and its cost is the size of the problem.
3. **Ask about past behavior, not opinion:** "Who hit this last, and what were they trying to do?" "What did they do instead, and what did it cost?" "What happens if we do nothing for three months?" Avoid "would you use X?"; people say yes. Record unknowns as open and continue.

```markdown
## Problem
<who> is trying to <outcome> when <situation>, but <obstacle>, so <cost>.

**Today:** <what they do now, and where it breaks>
**Outcome wanted:** <what is observably different when solved; baseline if known>
**Constraints:** <real limits, with source>

## Evidence
| Claim | Confirmed / Assumed | Source, or how to check |

## Not the problem
<nearby problems this leaves out>

## Open questions
- <question, who can answer, and what it would change>

## Next step
<make the call if the problem holds; otherwise the cheapest check of the riskiest assumption>
```

The problem statement must not name the requested solution. If it cannot be written without it, the problem is still unknown: say that. If the evidence shows no one has this problem, say so plainly.

## Make the call

A list of considerations with no decision is a failure, and so is agreeing because the user sounds keen.

1. **State the problem in one sentence:** who has it, and what it costs them.
2. **Check what already exists**, and which commitments this would interrupt. Finishing or exposing an existing capability usually beats adding one.
3. **Compare real options:** always include **do nothing** (what happens, and to whom), **no build** (a setting, default, copy change, document, or manual process), the **smallest useful version** (one user finishes one real task end to end), and **as proposed**. Weigh user value, how many and how often, cost to build, cost to keep, and how hard it is to undo. Use rough sizes with reasons, not numeric scores.
4. **Cut the scope.** Ask of each item: if this is missing on day one, does the user still get the outcome? The smallest version is thin but complete; half of a workflow is not a smaller product.

```markdown
## Call
**<Build / Build smaller / Test first / Don't build>**: <why, in two sentences>

## Options
| Option | User value | Cost to build and keep | Reversible? |

## Scope
- **Now:** <the outcome fails without it>
- **Later:** <item, and the signal that would bring it back>
- **Never:** <item that serves a different problem or user, and why>

## Case against this call
<the strongest argument, honestly put>

## What would change it
<the assumption that matters most, and the cheapest way to test it>

## How we will know
<observable result and when to check; what result means remove it>
```

Use **Test first** only when one unverified assumption decides the answer, and name the test. If the user overrules the call, record the decision and its reason, then help them do it well. Do not reargue without new evidence.

## Find the cuts

Every feature, setting, and layer charges rent: users must understand it and someone must maintain it. The goal is less to understand, not fewer lines.

1. **Name the core:** the one outcome this exists to deliver, and the shortest path to it. If it is unclear, ask; you cannot cut safely without it.
2. **List what is off that path:** features serving a past need, steps that collect what the system already knows, settings nearly everyone leaves alone, overlapping concepts, sources of truth that can disagree, machinery with one user or no remaining reason, and planned work that could wait.
3. **Find out why each exists.** Check callers, tests, git history, docs, and tickets. Many odd parts guard against a real failure. "Reason unknown" is a question, not a cut.
4. **Choose the lightest cut:** **remove**, **default** (decide for the user), **merge** with its duplicate, **hide** from the main path (the maintenance cost stays; say so), or **postpone**. Moving complexity to the user, another team, or a config file is not simplification.

```markdown
## Core
<the outcome, and the shortest path to it>

## Cuts
### 1. <Remove/Default/Merge/Hide/Postpone>: <what>
- **Evidence:** <Confirmed/Assumed, with source or check>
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

Rank by gain against risk and keep at most seven. For anything that stores user data or has outside callers, the first step is a usage check or a deprecation, not deletion. If it is already about as simple as its job allows, say so.

---
name: product-judgment
description: "Decide whether a proposed feature or product change is worth building, and at what size. Compares it with doing nothing and with smaller options, then gives a clear call (build, build smaller, test first, or don't build) with prioritized scope and explicit exclusions. Use when asked 'should we build this?', what belongs in v1, what to cut from a proposal, or how to prioritize a feature list. Not for finding the problem behind a vague request (use product-discovery), finding what a team should work on next (use opportunity-discovery), trimming something that already exists (use simplify-first), or choosing a technical approach (use engineering-judgment)."
---

# Product Judgment

Make the call. A list of considerations with no decision is a failure, and so is agreeing because the user sounds keen. The user owns the final decision; you owe them a clear recommendation and the strongest reason against it.

Output goes in chat. Do not plan tasks or write code.

## 1. State the problem in one sentence

Who has it, and what it costs them. If this cannot be written from what is known, say what is missing and suggest `product-discovery`. Do not fill the gap with a guess.

## 2. Check what already exists

Look in the product and repo for something that already solves all or part of this. Look also for commitments it would interrupt. Finishing or exposing an existing capability usually beats adding one.

## 3. Compare real options

Always include:

- **Do nothing:** what actually happens, and to whom.
- **No build:** a setting, default, copy change, document, or manual process.
- **Smallest useful version:** one user finishes one real task end to end.
- **As proposed.**

For each, weigh user value, how many people and how often, cost to build, cost to keep (support, maintenance, added choices on the screen), and how hard it is to undo. Use rough sizes with reasons. Do not invent numeric scores; false precision hides the judgment.

## 4. Cut the scope

Test every item: *if this is missing on day one, does the user still get the outcome?*

- **Now:** no, the outcome fails without it.
- **Later:** yes, and name the signal that would bring it back.
- **Never:** it serves a different problem or user.

Error handling, data safety, security, and basic accessibility of what ships are part of Now. They are not features to cut.

The smallest version is thin but complete. Half of a workflow is not a smaller product.

## 5. Make the call

```markdown
## Call
**<Build / Build smaller / Test first / Don't build>**: <why, in two sentences>

## Options
| Option | User value | Cost to build and keep | Reversible? |

## Scope
- **Now:** <items, each tied to the outcome>
- **Later:** <item, and the signal that would justify it>
- **Never:** <item, and why>

## Case against this call
<the strongest argument, honestly put>

## What would change it
<the assumption that matters most, and the cheapest way to test it>

## How we will know
<observable result and when to check; what result means remove it>
```

Use **Test first** when one unverified assumption decides the answer, and name the test. Do not use it to avoid deciding.

Label anything unverified as an assumption. If the user overrules the call, record the decision and its reason, then help them do it well. Do not reargue without new evidence.

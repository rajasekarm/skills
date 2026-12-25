---
name: engineering-judgment
description: "Choose a proportionate technical approach. Two modes: compare real options (architecture boundaries, data storage, build versus buy, library or service choice, sync versus async, migrations), or rethink an inherited design from first principles by separating real constraints from conventions, sizing the fundamentals, and rebuilding alternatives. Checks actual load, failure modes, operating cost, and reversibility in the repo, then recommends one direction and says what would change it. Use when asked 'should we use X or Y?', whether a design is over- or under-engineered, to reason from first principles, or when a design copies an existing form or its cost seems out of proportion to its job. Not for deciding whether the feature should exist (use product-judgment), planning one code change (use engineering-principles), or breaking chosen work into tasks (use plan-writer)."
---

# Engineering Judgment

Pick the simplest option that meets the requirements that actually exist, and be clear about its limits. Over-building for imagined scale and under-building for known risk are the same mistake: ignoring the evidence.

## Pick the mode

- **[Compare options](#compare-options):** the candidates are known, or the user asks "X or Y?". This is the default.
- **[Rethink from first principles](#rethink-from-first-principles):** the user asks for it, or the design is inherited or copied and its cost or complexity seems out of proportion to its job.

If no option in a comparison fits the confirmed requirements, offer to rethink. Do not switch modes silently.

## Rules for every mode

- **Output goes in chat.** Do not implement.
- **Match effort to the cost of being wrong.** If the decision is easy to reverse (a library behind one module, an internal function boundary), recommend in a few sentences and stop. Do the full analysis for stored data formats, public APIs, vendor lock-in, service splits, and security models.
- **Read the repo first:** architecture, data size, dependencies, and how similar problems are already solved.
- **Tag every requirement and input.** **Confirmed** cites `file:line`, a metric, a contract, or the user's statement. **Assumed** is believed but not verified. Never invent load figures, files, or behavior.
- **Ask at most two questions**, only where the answer would change the choice.
- **Show the arithmetic** where capacity or cost matters.
- **Check version-specific claims** about a library or service against current documentation. Say so if you could not.
- **"Company X does it", "industry standard", and "we may need it later" are not reasons** by themselves.
- **Change is not the default.** If the existing design is right, say that.

## Compare options

1. **List the requirements that separate the options:** load and data volume now, and growth with a basis; latency, consistency, and durability actually needed; what happens on failure and who is woken up; security, privacy, and compliance; who will operate it and what they know.
2. **Take two to four options**, always including the current approach or the plainest thing that could work: the existing database, a function in the existing service, a scheduled job.
3. **Judge each on:**
   - **Fit:** does it meet the confirmed requirements?
   - **Failure:** what breaks, how it is noticed, how it recovers. Consider retries, partial failure, and duplicate work.
   - **Cost to own:** new things to deploy, monitor, secure, upgrade, and learn. A new dependency must beat what is already there by enough to pay for this.
   - **Change:** how to migrate in, and how to get out.

```markdown
## Recommendation
<the option, and the one or two facts that decide it>

## What decides it
| Requirement | Confirmed / Assumed | Source |

## Options
| Option | Fit | Failure behavior | Cost to own | Way out |

## Accepted trade-offs
<what this option is worse at, and why that is acceptable now>

## Revisit when
<a measurable trigger: rows, requests per second, team count, cost>

## Implementation must
<only constraints that are easy to miss: idempotency, ordering, backfill, limits, rollback>

## Riskiest assumption
<what it is, and the cheapest check before committing>
```

Commit to one option. If the decision rests on an unknown, recommend the cheapest way to learn it and the option to choose for each result. If options are nearly equal, say so and take the one the team already knows.

## Rethink from first principles

Optimize the **function** (the outcome the system must deliver), not the **form** (today's way of delivering it). Go one or two levels deeper than usual, and stop once more depth would not change the answer.

1. **Capture the problem** as the user gave it, and the current approach. If there is none, use the one that would be copied by default. If no problem was given, ask for it.
2. **State the function** without naming any part of the solution. Good: "A recruiter sees search results that reflect edits within 5 seconds, at 200 queries per second." Bad: "We need a cache invalidation layer." If the user cannot, ask what would happen if the current solution vanished.
3. **List every assumption** the approach takes for granted, each a **constraint** (a limit it cannot escape: required latency, data volume, consistency, cost ceiling, law, an external contract) or a **convention** (inherited: a habit, a copied pattern, an old limit, a requirement nobody can trace to a need).
4. **Challenge each convention and each Assumed constraint.** Ask: how do we know this is true? What if the opposite were? What would another field do? What breaks if we are wrong? Are we asking the right question? Then ask "why is this needed?" until you reach a real constraint or "that's how it's done". Mark each **Kept**, **Dropped** (say what it protected against), or **Open** (say what would settle it). Never drop a Confirmed constraint because it is inconvenient.
5. **Size the fundamentals:** requests per second, bytes, round trips, latency budget, cost, hours to operate. Compare what the kept constraints alone require with what the current approach uses. A large gap means conventions add cost; a small one means the design is near its limits.
6. **Rebuild one or two alternatives** from the function and kept constraints only. For each, say how it delivers the function, which conventions it drops, its main risk, what would prove it wrong, and whether it can be reversed.

```markdown
## Problem and function
<the original text, the current approach, and the outcome with no solution named>

## Assumptions
| Assumption | Constraint / Convention | Confirmed / Assumed, with source | Kept / Dropped / Open |

## Fundamentals
<estimates with arithmetic; required against current; size of the gap>

## Options
| Option (current baseline first) | Delivers the function | Conventions dropped | Main risk | Reversible? |

## Recommendation
<the direction and why; whether this changed the direction or confirmed the current one>

## Cheapest next check
<the one measurement, prototype, or question that would most reduce uncertainty>

## Open questions
<each with who or what can settle it, or None>
```

Do not recommend a rewrite when the gap is small or the cheapest check has not been run. Arriving back at the current design is a valid result: it is now justified by constraints, not habit.

Sources: Shane Parrish, "First Principles: The Building Blocks of True Knowledge" (fs.blog/first-principles); James Clear, "First Principles: Elon Musk on the Power of Thinking for Yourself" (jamesclear.com/first-principles).

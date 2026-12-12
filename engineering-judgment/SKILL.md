---
name: engineering-judgment
description: "Choose a proportionate technical approach between real options: architecture boundaries, data storage, build versus buy, library or service choice, sync versus async, and migrations. Checks actual load, failure modes, operating cost, and reversibility in the repo, then recommends one option and says what would change the answer. Use when asked 'should we use X or Y?', whether a design is over- or under-engineered, or which approach fits. Not for breaking an inherited design down to its constraints and inventing alternatives (use first-principles), deciding whether the feature should exist (use product-judgment), or breaking chosen work into tasks (use plan-writer)."
---

# Engineering Judgment

Pick the simplest option that meets the requirements that actually exist, and be clear about its limits. Over-building for imagined scale and under-building for known risk are the same mistake: ignoring the evidence.

Output goes in chat. Do not implement.

## 1. Size the decision

- **Easy to reverse** (a library behind one module, an internal function boundary): recommend in a few sentences and stop.
- **Hard to reverse** (stored data format, public API, vendor lock-in, service split, security model): do the full analysis below.

Effort should follow the cost of being wrong, not how interesting the question is.

## 2. Establish what is required

Read the repo first: current architecture, data size, existing dependencies, and how similar problems are already solved. Then list only the requirements that separate the options, each tagged **Confirmed** (with `file:line`, metric, or the user's statement) or **Assumed**:

- Load and data volume now, and growth with a basis.
- Latency, consistency, and durability actually needed.
- What happens when it fails, and who is woken up.
- Security, privacy, and compliance limits.
- Who will operate it, and what they already know.

Ask at most two questions, only where the answer would change the choice. Never invent load figures.

## 3. Compare options

Use two to four, and always include the current approach or the plainest thing that could work: the existing database, a function in the existing service, a scheduled job.

Judge each on:

- **Fit:** does it meet the confirmed requirements? Show rough arithmetic where capacity matters.
- **Failure:** what breaks, how it is noticed, and how it recovers. Consider retries, partial failure, and duplicate work.
- **Cost to own:** new things to deploy, monitor, secure, upgrade, and learn.
- **Change:** how to migrate in, and how to get out.

Check version-specific claims about a library or service against current documentation. Say so if you could not.

A new dependency or service must beat what is already there by enough to pay for owning it. "Industry standard" and "we may need it later" are not reasons by themselves.

## 4. Recommend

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

Commit to one option. If the decision rests on an unknown, recommend the cheapest way to learn it and the option to choose for each result.

If the options are nearly equal, say so and take the one the team already knows. If the existing design is right, say that; change is not the default.

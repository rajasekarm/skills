---
name: product-discovery
description: "Find the real problem behind one feature request or product idea before anyone designs or builds it: who has it, what they are trying to get done, what they do today, and which claims are evidence versus assumption. Returns a one-page problem brief. Use when a request arrives as a solution ('add a dashboard'), when the user or outcome is unclear, or when asked what problem something solves. Not for choosing among many possible investments (use opportunity-discovery), deciding scope once the problem is clear (use product-judgment), or writing requirements and tasks (use plan-writer). Skip it for bug fixes and small, clear changes."
---

# Product Discovery

Most requests arrive as solutions. Find the problem underneath, and be honest about how much of it is known. A confident brief built on invented user needs is worse than no brief.

Output goes in chat. Do not propose features, design screens, or write code.

## 1. Check that discovery is needed

If the user, the problem, and the outcome are already clear, say so in one line, restate them, and stop. Do not turn a small change into a process.

## 2. Separate what was said

Quote the request. Then sort its contents:

- **Problem:** something that goes wrong or is too hard for someone.
- **Solution:** something to build. Ask what would be different for the user if it existed.
- **Constraint:** a deadline, contract, platform, or rule.

## 3. Look before asking

Read what is available: the current product, code, docs, tickets, and support notes. Find how people do this today, including workarounds. The current workaround is the real competitor, and its cost is the size of the problem.

Tag every claim:

- **Confirmed:** backed by a source you can cite (`file:line`, ticket, metric, or the user's direct experience).
- **Assumed:** plausible, not shown.

Code shows what the product does. It does not show what users need. Never invent personas, quotes, or numbers.

## 4. Ask only what changes the answer

Ask at most three questions, in one message, each about something you could not find and whose answer would change the problem statement. Prefer past behavior over opinion:

- "Who hit this last, and what were they trying to do?"
- "What did they do instead, and what did it cost them?"
- "What happens if we do nothing for three months?"

Avoid "would you use X?"; people say yes. If the user does not know, record it as open and continue.

## 5. Return the brief

```markdown
## Problem
<who> is trying to <outcome> when <situation>, but <obstacle>, so <cost>.

**Today:** <what they do now, and where it breaks>
**Outcome wanted:** <what is observably different when solved; baseline if known>
**Constraints:** <real limits, with source>

## Evidence
| Claim | Confirmed / Assumed | Source, or how to check |

## Not the problem
<nearby problems this brief leaves out>

## Open questions
- <question, who can answer, and what it would change>

## Next step
<product-judgment if the problem holds; otherwise the cheapest check of the riskiest assumption>
```

The problem statement must not name the requested solution. If it cannot be written without it, the problem is still unknown: say that.

If the evidence shows no one has this problem, say so plainly. That is a useful result.

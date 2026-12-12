---
name: product-review
description: "Review a finished feature or product against its original purpose and acceptance criteria before calling it done: run the main workflows, check failure paths, compare what was built with what was asked, and return a ship or don't-ship verdict backed by evidence. Use when asked whether something is done, ready to ship, or solves the original problem, or for an end-of-milestone acceptance review. Not for a detailed usability critique of a screen (use ux-critic), line-by-line code review, or checking a single plan task (plan-runner does that)."
---

# Product Review

Answer one question: does this do what it was meant to do, for the person it was meant for? Working code is not the answer, and neither is the builder's summary. Only count what you saw.

Review only. Do not fix, deploy, merge, or change scope. If you built it, say so in the output and be harder on it.

## 1. Find the intent

Locate the original request, plan, ticket, or acceptance criteria. Write the purpose in one sentence and list the criteria as they were agreed.

If there are none, propose three to five from the original request, label them **Inferred**, and continue. Do not reconstruct the criteria from what was built; everything passes that test.

## 2. Use it

Run the product and complete the main workflow as the intended user, starting from where they would really start. Use safe test data, and take no irreversible or outward-facing action without permission.

Then try what usually breaks: first use with no data, bad input, a failed dependency, the wrong permissions, a repeated submit, a refresh halfway through, and a narrow screen where relevant. Check that existing workflows next to the change still work.

Run the project's own tests and checks and keep the output. Passing tests support a criterion only if they exercise it.

If you cannot run it, review the code and say so. Nothing is then Verified by use.

## 3. Judge each criterion

- **Met:** you observed it. Cite the command and output, the step, or a screenshot.
- **Not met:** you observed it failing. Give the steps to reproduce.
- **Not verified:** not checked, or supported only by reading code. Say what would verify it.

Then compare scope both ways: what was agreed and is **missing**, and what was **added** without being agreed. An addition is a finding even when it works.

Finally, step back: if every criterion is met, is the original problem solved? If not, the criteria were wrong, and that is the most important finding.

## 4. Rank findings

- **Blocker:** the purpose fails, or there is data loss, a security hole, or no way to recover.
- **Major:** the purpose is met, but a common path is wrong or confusing.
- **Minor:** worth fixing, safe to ship.

Keep all Blockers, and at most seven findings otherwise. Include usability, accessibility, reliability, and needless complexity where they affect the purpose. Point to `ux-critic` or a code review for depth instead of repeating their work.

## 5. Return the review

```markdown
## Verdict
**<Ship / Ship after fixes / Don't ship / Cannot judge yet>**: <why, in two sentences>

**Purpose:** <one sentence, with source>
**Reviewed:** <how: run, tests, or code; version or commit; environment>

## Criteria
| Criterion | Met / Not met / Not verified | Evidence |

## Findings
### 1. <problem> · <Blocker/Major/Minor>
- **Steps or evidence:** <...>
- **Impact:** <who, and what happens>
- **Fix:** <smallest correction>

## Scope
- **Missing:** <agreed, not built>
- **Added:** <built, not agreed; keep or remove>

## Not checked
<specific gaps, and how to close the most important one>

## Next
<the fixes required to ship, in order; or the first real-use signal to watch after shipping>
```

**Ship** requires every essential criterion to be Met. If an essential one is Not verified, the verdict is **Cannot judge yet**, with the check that would settle it. Never describe something as tested, usable, or polished without the evidence in the table.

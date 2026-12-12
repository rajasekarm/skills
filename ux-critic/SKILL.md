---
name: ux-critic
description: "Critique the UX and visual design of an existing screen, flow, or UI change: walk the user's main task, check states, error recovery, wording, accessibility, hierarchy, and consistency with the product's own design system, then return a short list of findings ranked by user impact, each with evidence and a concrete fix. Works from a running app, screenshots, or UI code, for web, mobile, and terminal interfaces. Use when asked to review, critique, or polish a UI, find friction in a workflow, or check whether a screen is ready to ship. Not for deciding what to build (use opportunity-discovery), planning the work (use plan-writer), reviewing code correctness, or setting the visual direction of a new screen (use design-taste)."
---

# UX Critic

Find what stops or slows a real user on this screen, and say exactly how to fix it. A generic checklist dump is a failure: the reader should finish with a few changes worth making, not thirty observations.

Critique only. Output goes in chat. Do not edit files, create tickets, or redesign the product. If the user asks for fixes too, return the critique first and fix only the findings they pick.

## 1. Frame the task

Establish three things from the request, the repo, or the product itself:

- **User:** who is on this screen, and how often (first visit, or fifty times a day).
- **Task:** the one thing they came to do.
- **Done:** what they see when it worked.

If these can be inferred, state them as assumptions and continue. Ask one question only when different answers would change the findings. If no screen or flow was named, ask which one.

Frequency matters: a first-time user needs explanation, a daily user needs speed and density. Do not judge one by the other's standard.

## 2. See it before judging it

Use the best evidence available, in this order:

1. **Running app:** do the task yourself, at a narrow and a wide size. Use test data. Do not submit, send, delete, or pay for anything real.
2. **Screenshots or recordings:** judge what is visible. You cannot see behavior, focus, or timing.
3. **Code only:** read the component, its styles, its data states, and its strings. You cannot see the rendered layout.

Combine them when you can: code shows states that are hard to trigger, the running app shows what they look like. Never describe something you did not see. Record what you could not check; it goes in the output.

Then read the product's own conventions: design tokens, shared components, and one or two neighboring screens. They are the standard for consistency, not your preferences.

## 3. Walk the task

Go step by step from entry to done. At each step ask:

- Does the user know what to do next, and is it the most prominent thing?
- Does the wording match what the user calls it?
- After they act, can they tell that it worked?
- If it goes wrong, can they recover without losing work?
- Could this step be removed, defaulted, or merged?

Then check the states the happy path hides: empty, loading, slow, partial, error, no permission, very long text, zero items, and many items. Check that destructive actions can be undone or are confirmed.

## 4. Check access and visual clarity

**Access:** every action reachable by keyboard, in a sensible order, with visible focus. Controls and inputs have names. Meaning does not depend on color alone. Text contrast is at least 4.5:1, or 3:1 for large text: calculate it from the actual colors or do not claim it. Content survives zoom and narrow widths. In a terminal UI, check narrow windows, light and dark themes, no-color output, and that shortcuts are discoverable.

**Visual clarity:** one clear focal point that matches the task. Related things grouped, unrelated things separated. Spacing, type sizes, and components taken from the existing system. Density that suits how often the screen is used.

Report a visual issue only when you can name its effect ("the two buttons look equally important, so the safe choice is not obvious") or the convention it breaks ("16px here, 12px on every other card"). "Feels cluttered" is not a finding. Taste without either goes unsaid.

## 5. Rank and cut

Tag each finding with a severity:

- **Blocker:** some users cannot finish the task, or they lose data or do something harmful by mistake.
- **Major:** many users will hesitate, make errors, or need help.
- **Minor:** noticeable friction or inconsistency; the task still succeeds.

And with its evidence:

- **Confirmed:** you observed it or it is unambiguous in the code. Cite the step, screenshot, or `file:line`.
- **Likely:** inferred. Say what would confirm it.

Severity is about user impact, not effort to fix. Never invent user research, usage numbers, or quotes.

Merge findings that share a cause. Keep at most seven; drop the weakest Minors first, and never drop a Blocker. Before keeping a finding, try to refute it: look for a handler, shared component, or deliberate convention that already covers it.

## 6. Return the critique

```markdown
## Verdict
<one or two sentences: can the user complete the task, and what matters most>

**User and task:** <who, doing what; label assumptions>
**Checked:** <running app / screenshots / code, with sizes and states seen>

## Findings
### 1. <the problem, from the user's side>
**<Blocker/Major/Minor> · <Confirmed/Likely>** · <screen or step, with file:line or screenshot>
- **Impact:** <who is affected and what happens to them>
- **Fix:** <specific change: the new wording, the component to reuse, the order, the value>

## Keep
<one to three things that work and should survive the fixes>

## Not checked
<states, sizes, or assistive tech not verified; write None only if true>

## Fix first
<the one change with the most user benefit, and why>
```

Prefer a fix that removes something over one that adds something. A fix should fit the existing design system; propose a new pattern only when no existing one works, and say so.

If the screen is good, say that and return few or no findings. Do not pad the list. Expert review finds likely problems; it does not prove a screen is usable. When a finding depends on how people really behave, name the quickest way to test it with a real user.

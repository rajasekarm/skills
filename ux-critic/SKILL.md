---
name: ux-critic
description: "Critique an existing UI or set its visual direction. Two modes: critique a screen, flow, or UI change by walking the user's main task and checking states, error recovery, wording, accessibility, and hierarchy, returning a few findings ranked by user impact; or set the look of a new or generic screen (hierarchy, typography, spacing, color, density) as concrete values a developer can apply. Both start from the product's own design system. Works from a running app, screenshots, or UI code, for web, mobile, and terminal interfaces. Use when asked to review, critique, or polish a UI, find friction, check whether a screen is ready to ship, design a screen's look, or fix one that looks generic, cluttered, or inconsistent. Not for deciding what to build (use product-judgment), checking a finished feature against its acceptance criteria (use product-review), planning the work (use plan-writer), or reviewing code correctness."
---

# UX Critic

Help a real user finish their task on this screen. Say exactly what to change and why, in a few items worth acting on. A checklist dump is a failure, and so is "make it cleaner".

## Pick the mode

- **[Critique](#critique):** the screen or flow exists and the question is what is wrong with it. This is the default for "review" or "polish".
- **[Direction](#direction):** the question is how it should look: a new screen, or one that looks generic, cluttered, or inconsistent.

If both are asked for, critique first, then give direction for the visual findings only.

## Rules for every mode

- **Output goes in chat.** Do not edit files, create tickets, or redesign the product unless asked. If the user wants fixes too, return the output first, change only what they pick, then check the rendered result.
- **Frame the job:** who is on this screen and how often, the one thing they came to do, and what they see when it worked. State these as assumptions if inferred. Ask only if the answer would change the result. A first-time user needs explanation; a daily user needs speed and density.
- **See it before judging it.** Best evidence first: the running app at a narrow and a wide size, then screenshots, then code. Use test data, and do not submit, send, delete, or pay for anything real. Never describe what you did not see; list it under Not checked.
- **The product's conventions win by default.** Read its tokens, shared components, and two or three neighboring screens. Break a convention only for a reason you can state, and say whether the change applies everywhere.
- **Every reason names an effect on the user or a broken convention**, never "looks better" or "feels cluttered".
- **Access is a constraint, not a preference:** every action works by keyboard, in a sensible order, with visible focus. Controls have names. Meaning never depends on color alone. Text contrast is at least 4.5:1 (3:1 for large text), calculated from the actual colors or not claimed. Content survives narrow widths and 200% zoom. Check light and dark if both exist. In a terminal, also check no-color output and discoverable shortcuts.
- **Never invent** user research, usage numbers, or quotes.

## Critique

1. **Walk the task from entry to done.** At each step: is the next action obvious and most prominent? Does the wording match the user's? Can they tell it worked? Can they recover without losing work? Could the step be removed, defaulted, or merged?
2. **Check the hidden states:** empty, loading, slow, partial, error, no permission, very long text, zero items, and many items. Destructive actions can be undone or are confirmed.
3. **Check access and clarity:** one focal point that matches the task, related things grouped, and spacing, type, and components from the existing system.
4. **Rank by user impact, not effort.**
   - **Blocker:** some users cannot finish, lose data, or do harm by mistake.
   - **Major:** many users hesitate, make errors, or need help.
   - **Minor:** friction or inconsistency; the task still succeeds.
5. **Tag the evidence:** **Confirmed** (observed, or unambiguous in code; cite the step, screenshot, or `file:line`) or **Likely** (inferred; say what would confirm it).
6. **Cut.** Try to refute each finding: look for a handler, shared component, or deliberate choice that covers it. Merge findings that share a cause. Keep at most seven and never drop a Blocker.

```markdown
## Verdict
<can the user complete the task, and what matters most>

**User and task:** <who, doing what; label assumptions>
**Checked:** <running app / screenshots / code, with sizes and states seen>

## Findings
### 1. <the problem, from the user's side>
**<Blocker/Major/Minor> · <Confirmed/Likely>** · <screen or step, with file:line or screenshot>
- **Impact:** <who is affected and what happens to them>
- **Fix:** <the new wording, component to reuse, order, or value>

## Keep
<one to three things that should survive the fixes>

## Not checked
<states, sizes, or assistive tech; None only if true>

## Fix first
<the one change with the most user benefit, and why>
```

Prefer a fix that removes something. Propose a new pattern only when no existing one works, and say so. If the screen is good, say that and do not pad the list. When a finding depends on how people really behave, name the quickest way to test it with a real user.

## Direction

1. **Name the job of the look.** What must the user notice first, second, and third? Is the screen scanned, read, compared, or operated? What should it feel like, in terms that rule something out? "Calm and dense, like a tool used all day" does; "modern and clean" does not. If there is no design system yet, define only what this screen needs.
2. **Decide in this order.** Earlier decisions fix more; do not use color to repair bad grouping.
   1. **Content:** remove or shorten what does not serve the job. Use real content, including long and empty cases.
   2. **Grouping:** space before borders, borders before boxes, no cards inside cards.
   3. **Hierarchy:** one focal point and one primary action. Quiet the others instead of making it louder.
   4. **Typography:** few sizes and weights, clear steps, comfortable line length, aligned figures for compared numbers.
   5. **Spacing:** one scale, with more space between groups than inside them.
   6. **Color:** mostly neutral. Accent for action, status colors only for status.
   7. **Detail:** radius, shadow, icons, and motion follow one rule each. Motion explains a change or is absent, and respects reduced-motion settings.
3. **Remove the generic.** Ask what would be lost without each decorative element. Common filler: meaningless gradients, an icon on every heading, badges everywhere, identical cards for every section, centered body text, headings that restate the page title.

```markdown
## Direction
<two sentences: the job, and the visual idea that serves it>

## Keep
<existing conventions this relies on, with file or token names>

## Changes
| Where | Now | Change to | Why |

## Rules to reuse
<three to six rules, with tokens or values, that also settle the next screen>

## Not checked
<what was not seen rendered: sizes, themes, states>
```

Order changes by effect and keep at most eight, with exact values. When two directions are truly viable, show both with the trade-off, recommend one, and let the user choose. If the design already works, say so and stop.

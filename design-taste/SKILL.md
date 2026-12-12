---
name: design-taste
description: "Set or sharpen the visual direction of a UI: hierarchy, typography, spacing, color, density, and component consistency, expressed as concrete values a developer can apply. Starts from the product's existing design system. Use when designing a new screen's look, when an interface looks generic, cluttered, or inconsistent, or before styling UI code. Not for workflow friction, states, or usability findings on an existing flow (use ux-critic), or for deciding what the screen should do (use product-judgment)."
---

# Design Taste

Good visual design makes the important thing obvious and everything else quiet. Give a direction with reasons and exact values, not adjectives. "Make it cleaner" helps no one.

Return the direction in chat. Change UI code only if the user asked for that; then apply the direction and check the rendered result.

## 1. Read what exists

Before proposing anything, find the design tokens, theme, shared components, and two or three neighboring screens. Look at them rendered when possible. Write down the conventions in use: type sizes, spacing steps, radii, color roles, density.

These win by default. Break one only for a reason you can state, and say whether the change should apply everywhere. If there is no system yet, define only what this screen needs.

## 2. Name the job

One sentence each:

- What must the user notice first, second, and third?
- Is this screen scanned, read, compared, or operated? How often?
- What should it feel like, in terms that rule something out? "Calm and dense, like a tool used all day" rules out large hero areas. "Modern and clean" rules out nothing.

## 3. Decide, in this order

Earlier decisions fix more than later ones. Do not use color to repair bad grouping.

1. **Content:** remove or shorten what does not serve the job. Use real content, including long and empty cases.
2. **Grouping and layout:** closeness shows relationship. Use space before borders, and borders before boxes. Avoid cards inside cards.
3. **Hierarchy:** one primary focal point and one primary action. Make others quieter instead of making the main one louder.
4. **Typography:** few sizes and weights, with clear steps. Comfortable line length for reading text; aligned figures for numbers that are compared.
5. **Spacing:** values from one scale. More space between groups than inside them.
6. **Color:** mostly neutral. Accent for action, and status colors only for status, always with text or an icon as well.
7. **Detail:** radius, shadow, icons, and motion follow one rule each. Motion explains a change or is absent, and respects reduced-motion settings.

**Constraints, not preferences:** text contrast of at least 4.5:1 (3:1 for large text), calculated from the actual colors; visible focus; usable at narrow widths and 200% zoom; light and dark both checked if both exist.

## 4. Remove the generic

For each decorative element, ask what would be lost without it. Common filler: gradients with no meaning, an icon on every heading, badges on everything, every section in an identical card, centered body text, and headings that restate the page title. Keep one only if it does a job here.

## 5. Return the direction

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

Order changes by effect and keep at most eight. Every reason names an effect on the user or a convention, never only "looks better".

When two directions are truly viable, show both with the trade-off, recommend one, and let the user choose. If the design already works, say so and stop.

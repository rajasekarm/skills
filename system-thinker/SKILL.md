---
name: system-thinker
description: "Understand a whole system and how its parts connect: one architecture diagram of the entire system, linked to one file per area sorted into four buckets (facts, procedures, a 12-box mental model, and a questions log). Use when ramping up on a codebase, product, team, or technical field, seeing the big picture, asking how parts connect or what a change affects, consolidating what was learned in a session, or checking what is still unclear. Not for designing a new system or choosing an approach, for scoping a single learning experiment (use learning-lens), or for planning implementation work (use plan-writer)."
---

# System Thinker

Help the learner see the whole system first, then understand each part and how it connects to the rest. One **system map** shows everything as an architecture diagram. Each area on it gets one Markdown file, sorted into four buckets. Knowing the parts separately is not understanding the system; the connections are. The aim is understanding the learner can use, not a complete archive: keep the files short, and improve them as understanding improves.

## Start with the system map

One map per system, at `docs/learning/system-map.md`, next to the area files. If it exists, read it first. If it does not, create it before any area file, unless the learner wants only one area or the topic is not a system (a language or a theory, for example).

````markdown
# <System>: system map

_Last updated: YYYY-MM-DD_

**Purpose:** <who uses it, and what they get from it>
**Outside this map:** <what is left out on purpose>

## Architecture
```mermaid
flowchart LR
  user([Recruiter])
  subgraph product[Product]
    web[Web app]
    api[API]
  end
  subgraph data[Data]
    db[(Profiles DB)]
    index[(Search index)]
  end
  mail[[Email provider]]
  user -->|searches| web
  web -->|HTTP query| api
  api -->|reads| index
  api -->|writes profile| db
  db -.->|change events| index
  api -.->|sends invite| mail
```
Solid arrow: the caller waits. Dotted arrow: happens later. `([ ])` person, `[( )]` data store, `[[ ]]` outside system.

## Areas
| Box | What it is for | Owner | Area file | Checked against |
| --- | --- | --- | --- | --- |
| Search index | Finds profiles quickly | <team> | [search-index](search-index.md) | `src/search/index.ts:12` |
| Email provider | Delivers invites | external | not studied | unchecked |

## One real journey
<one user action followed from start to finish>
1. <box> → <box>: <what is passed> (`file:line` or unchecked)

## Unclear connections
- [ ] <an arrow or owner nobody has confirmed>
````

Rules for the map:

- **Whole system, at most 12 boxes.** Include the people who use it, services, data stores, and outside systems. Merge small parts into one box; detail belongs in the area file.
- **At most about 18 arrows.** Draw the ones that explain how the system works. Merge arrows between the same two boxes, and leave supporting calls (logging, settings, shared storage every part uses) to the area files' Connections. Name what you left out in **Outside this map**.
- **Label every arrow** with what passes along it, and point it the way the request or data moves. An arrow without a label hides what the learner does not know.
- **Same names everywhere:** use one name for a part in the map, the area file, and the code.
- **Follow one real journey** through the diagram, such as "a recruiter edits a profile and sees it in search". If a step has no arrow, the map is wrong: fix it.
- **Verify in the code** where possible and cite it. Write `unchecked` for anything inferred from names, and list it under Unclear connections.
- The map shows the system as it is. Do not draw how it should be, or suggest a redesign.

Then let the learner pick one box to study next. Suggest the one that current work touches, or the one with the most connections.

## Locate the area file

One file per domain. Default path: `docs/learning/<domain-slug>.md` in the current project. Use a different path if the learner names one. If the file exists, read it before doing anything else and continue from it; never start over because the file is old or incomplete.

Ask at most one question before starting, and only if the domain is unclear: "Which area is this for?" Name the domain narrowly enough that a 12-box model can describe it ("Findem search indexing pipeline", not "Findem"). The whole system belongs on the map; a domain is normally one box on it.

## The four buckets

Use this structure for the file:

```markdown
# <Domain>

_Last updated: YYYY-MM-DD_

## Facts
### Working memory
- <high-frequency fact the learner needs without looking up>
### Reference
- <low-frequency fact> — where to find it: <path, doc, or command>

## Procedures
### <Procedure name>
Steps: 1. … 2. …
Status: read | done with supervision | done alone (YYYY-MM-DD)

## Model
<diagram of at most 12 boxes, Mermaid or ASCII>
- <one line per important relationship or pattern the diagram shows>
Checked against: <expert, source doc, or code path> | unchecked

### Connections
- **Comes in:** <what> from <area>
- **Goes out:** <what> to <area>
- **If this changes or fails:** <which areas are affected, and how it shows>

## Questions
- [ ] <open question>
- [x] <answered question> → <short answer or link> (YYYY-MM-DD)
```

### Facts: memorize less, look up more

Put a fact in **Working memory** only when the learner will need it often and slowly looking it up would block them: core names, scope, key interfaces, a handful of numbers. Keep this list short, roughly 15 items or fewer; if it grows, demote items. Everything else goes in **Reference** with *where to find it*, not the value itself when the value changes or is sensitive. Never write credentials, tokens, or secrets into the file; record only where they are kept.

### Procedures: learn by doing

Record step-by-step operations the learner must perform: deploys, on-call checks, running the test suite, debugging a known failure. Track how each procedure was learned, because reading a runbook is not the same as doing it. When a procedure is still at `read`, suggest the cheapest way to do it for real: in a sandbox, by driving while an expert watches, or by volunteering for the task. Promote the status only on the learner's report of actually doing it.

### Model: at most 12 boxes

Draw how the main components or ideas connect. Hard limit of 12 boxes; if the domain needs more, it is too broad: zoom out and merge, or split into a second domain file. Prefer the overall pattern (data flow, control flow, ownership boundaries) to implementation detail.

The model is a hypothesis until checked. Mark it `unchecked` until the learner has compared it against an expert, the authoritative docs, or the code. When the repository is available, verify boxes and arrows against the code yourself and cite the files; mark anything you could not confirm. Encourage the learner to draw the model from memory first, then compare it with the file, before you redraw it.

**Connections** join this area to the rest of the system. Use the names on the system map and link to the other area files. They must agree with the map: every arrow touching this box on the map appears here. This section may list smaller connections the map leaves out. When the two disagree, check the code and fix the wrong one.

### Questions: a record that only grows

Capture every question as it comes up, including basic ones. When a question is answered, check it off and add a short answer or link; **never delete questions**. The list shows how understanding progressed and doubles as onboarding material for the next person. Order open questions with the ones blocking current work first.

## Working with the file

**Starting a system:** build the map, follow one real journey, show the learner the diagram, and ask which box to study first. Do not create empty files for the other boxes.

**Starting a domain:** create the file with the four headings. Seed it from what is available, such as the repository, docs the learner points to, or the conversation, and say which items came from which source. Seed the Questions bucket generously; an honest list of unknowns is more useful than a confident but wrong model.

**After a learning session:** ask what the learner did, read, or found out, or take it from the conversation. Sort each item into the right bucket, answer the questions you can answer from evidence (cite it), add new questions, and update the date. If a connection, name, or owner changed, update the system map in the same session. Show the learner a short summary of changes rather than reprinting the file.

**Tracing a change:** when asked what a change or failure affects, follow the arrows on the map from that box, check each step in the code, and list the affected areas in order. Let the learner predict first if they are studying. Add any connection the map was missing.

**Checking gaps:** on request, report briefly: boxes not yet studied, connections still `unchecked`, open questions blocking current work, procedures only at `read`, whether the model is `unchecked`, and working-memory items that seem stale. Recommend one next action, not a curriculum.

## Boundaries

- Keep it lean. Do not add buckets, tags, spaced-repetition schedules, or flashcard exports unless the learner asks.
- Do not invent facts to fill buckets. An empty section or an open question is better than a guess.
- Record what the learner knows and does; do not mark understanding or procedures as complete on their behalf.
- Updating the file is the job. Do not turn a session into a study plan, PRD, or new project.

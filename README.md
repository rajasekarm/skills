# skills

My personal collection of agent skills. Each top-level folder is one skill that works in both **Claude Code** and **OpenAI Codex**, and can be installed user-wide or into a single project.

| Skill | What it does | Invoke |
| --- | --- | --- |
| [plan-writer](plan-writer/SKILL.md) | Turn a discussion, bug, or ticket into numbered requirements, clarify every ambiguous case with you, then write one `plan.md` where every task satisfies a requirement and has a concrete check. Planning only. | Claude: `/plan-writer` · Codex: `$plan-writer` |
| [plan-runner](plan-runner/SKILL.md) | Execute a `plan.md`: the main agent coordinates, subagents implement, every task is re-verified and recorded in the plan. | Claude: `/plan-runner <plan.md>` · Codex: `$plan-runner <plan.md>` |
| [learning-lens](learning-lens/SKILL.md) | Clarify what you want to learn from a project idea and scope the smallest useful experiment. | Claude: `/learning-lens` · Codex: `$learning-lens` |
| [system-thinker](system-thinker/SKILL.md) | Understand a whole system: one architecture diagram of how everything connects, linked to one file per area with four buckets (facts, procedures, a 12-box mental model, and a questions log). | Claude: `/system-thinker` · Codex: `$system-thinker` |
| [opportunity-discovery](opportunity-discovery/SKILL.md) | Staff engineer's companion: gather system, user, org, and industry signals and rank the top 3 things to build next, with evidence. | Claude: `/opportunity-discovery` · Codex: `$opportunity-discovery` |
| [first-principles](first-principles/SKILL.md) | Reason from first principles: state the function, split assumptions into real constraints and inherited conventions, challenge each, size the fundamentals, and rebuild alternatives. | Claude: `/first-principles` · Codex: `$first-principles` |
| [ux-critic](ux-critic/SKILL.md) | Critique a screen or flow: walk the user's task, check states, accessibility, and visual clarity, and return at most seven ranked findings with evidence and fixes. | Claude: `/ux-critic` · Codex: `$ux-critic` |
| [product-discovery](product-discovery/SKILL.md) | Find the real problem behind a feature request or idea: who has it, what they do today, and what is evidence versus assumption. Returns a one-page problem brief. | Claude: `/product-discovery` · Codex: `$product-discovery` |
| [product-judgment](product-judgment/SKILL.md) | Decide whether a proposed feature is worth building and at what size, with a clear call, prioritized scope, and explicit exclusions. | Claude: `/product-judgment` · Codex: `$product-judgment` |
| [design-taste](design-taste/SKILL.md) | Set the visual direction of a UI (hierarchy, typography, spacing, color, density) as concrete values that fit the existing design system. | Claude: `/design-taste` · Codex: `$design-taste` |
| [simplify-first](simplify-first/SKILL.md) | Find what to remove, merge, default, or postpone in an existing product, feature, or plan, with evidence and what is lost. | Claude: `/simplify-first` · Codex: `$simplify-first` |
| [engineering-judgment](engineering-judgment/SKILL.md) | Choose a proportionate technical approach between real options, based on actual requirements, failure modes, cost to own, and reversibility. | Claude: `/engineering-judgment` · Codex: `$engineering-judgment` |
| [engineering-principles](engineering-principles/SKILL.md) | Plan a code change in strict order: question the requirement, delete, simplify, accelerate feedback, then automate. Returns a short change brief. | Claude: `/engineering-principles` · Codex: `$engineering-principles` |
| [product-review](product-review/SKILL.md) | Review a finished feature against its original purpose and acceptance criteria, and return a ship verdict backed by evidence. | Claude: `/product-review` · Codex: `$product-review` |

Run `./install.sh --list` for the live list.

To see the running plan task in the Claude Code status bar (`▶ csv-export · M1/T2 In progress: … · 1/3 done`), set `"statusLine": {"type": "command", "command": "~/.claude/skills/plan-runner/scripts/statusline.sh"}` in `~/.claude/settings.json`.

For a side pane (Claude Code terminal and Desktop) with the active milestone's tasks and its PR link, add the `plan-runner/mod` folder to `CLAUDE_CODE_PLUGIN_DIRS` in the `env` block of `~/.claude/settings.json`, then type `/plan-panel`. While plan-writer gathers requirements it shows a Planning view (each R with Confirmed ● / Assumed ○, case counts, open questions); once tasks exist it shows the active milestone. It opens by itself when a draft or an In progress task appears.

## Agents

Agents are workers with their own fresh context and limited tools: they take a brief and return a report. Use one when the job should be independent of the session that did the work (a reviewer) or would flood your main context. Keep anything that needs back-and-forth with you as a skill.

Skills say what to do; agents do it, each on a model sized to the job. The main session stays the architect (plan-writer runs there, because it talks to you).

| Agent | Claude Code | Codex | Used by | Job |
|---|---|---|---|---|
| [code-explorer](agents/code-explorer/) | haiku, read-only | `code_explorer`, `gpt-6-luna` | plan-writer | Read code, return facts tagged Confirmed (`file:line`) or Assumed |
| [coder](agents/coder/) | opus | `gpt-6.2-sol` | plan-runner | Implement one task inside its Files |
| [verifier](agents/verifier/) | opus | `gpt-6.2-sol` | plan-runner | Run Verify, review the diff, return PASS/FAIL with command and raw output |

Claude Code agents get a tool allowlist (code-explorer and verifier cannot edit). Codex subagents inherit the parent session's sandbox, so there the read-only rules are instructions only.

Each agent is a folder under `agents/` with one file per host:

```text
agents/<agent>/
  claude.md    # Claude Code agent: frontmatter (name, description, model, tools) + instructions
  codex.toml   # Codex custom agent: name, description, model, developer_instructions (install.sh copies it: Codex ignores symlinked agent files)
  requires     # skills this agent needs, one per line; install.sh installs them with the agent
```

When an agent follows a skill's rules, point at the skill instead of copying them. The three agents above have no skill of their own, so their instructions live in the agent files: keep `claude.md` and `codex.toml` in sync. Use the skill directly when you want back-and-forth; use the agent when you only want the result, for example from `plan-runner` or in parallel with other work.

In Claude Code, ask for an agent by name or check it with `/agents`. In Codex, ask Codex to spawn it by name.

## Plan, then run

`plan-writer` and `plan-runner` are a pair. One decides *what* to build and how to check it; the other gets it built and checked. You review at two points: the plan, and each milestone demo.

```text
you ──► /plan-writer "add CSV export"
          │  reads the repo, writes docs/plans/csv-export/plan.md
          ▼
you review and edit plan.md
          │
you ──► /plan-runner docs/plans/csv-export/plan.md
          │  main agent = coordinator
          │  for each Ready task:
          │    mark In progress → coder implements → verifier runs Verify
          │    → mark Done + add a Progress line (one task at a time)
          ▼
stops at the milestone Demo ──► you accept ──► next milestone
```

### 1. Write the plan

```text
/plan-writer Plan CSV export for signed-in users. Reuse existing auth.
```

It produces a single file, `docs/plans/<slug>/plan.md`:

```markdown
## Graph
M1/T1 → (M1/T2 ∥ M1/T3) → M2/T1

## M1: Export API returns correct CSV
**Demo:** `curl -H "Auth: …" localhost:3000/api/orders/export` returns a header and 3 rows.

| Task | Do | Files | Depends | Verify | Status |
| --- | --- | --- | --- | --- | --- |
| T1 | Add `toCsv(rows)` serializer | `src/export/csv.ts` (new) | None | `npm test csv` passes | Ready |
| T2 | Add `GET /api/orders/export` | `src/routes/orders.ts` | T1 | curl returns 200 + CSV | Draft |
| T3 | Reject unauthenticated export | `src/routes/orders.ts` | T1 | curl without auth → 401 | Draft |
```

Rules the plan follows:

- **Milestone** = something you can demonstrate, with a `**Demo:**` line. At most 5 per plan.
- **Task** = one reviewable change (about one PR), with the files to touch and a concrete **Verify** check. At most 7 per milestone.
- **Depends** + the **Graph** line show what waits for what (`→`) and what can run in parallel (`∥`).
- **Ready** only when every dependency is Done and nothing is undecided. Open decisions stay in **Open questions** and keep tasks Draft.
- Optional `### M1/T2 notes` hold only decisions an agent shouldn't make alone: contracts, chosen approach, code to reuse, constraints, edge cases.

The plan also has Goal, Context, Done when, Decisions, Open questions, and a Progress log. Template: [plan-writer/assets/plan.md](plan-writer/assets/plan.md).

### 2. Run the plan

```text
/plan-runner docs/plans/csv-export/plan.md          # whole plan, milestone by milestone
/plan-runner docs/plans/csv-export/plan.md M1       # one milestone
/plan-runner docs/plans/csv-export/plan.md M1/T2    # one task (good for a first try or a retry)
/plan-runner docs/plans/csv-export/plan.md auto     # whole plan, unattended, on branch plan/csv-export
```

What the coordinator does:

1. Checks the plan and asks once whether it may commit (one commit per verified task).
2. Picks Ready tasks and sends each to the **coder** agent with a self-contained brief. Agents never edit `plan.md`.
3. Uses a **Workflow** (Claude Code) instead when several Ready tasks touch separate files: they are implemented in parallel git worktrees, then merged and verified one by one.
4. Sends each task to the **verifier** agent, which runs Verify and reviews the diff. Only its exact command and raw output count as evidence; the coder saying "done" does not.
5. Right after each task passes, updates the plan: Status → Done, plus a Progress line such as
   `- 2026-11-05 M1/T1 Done — npm test csv → 12 passed (committed)`.
   Dependents become Ready only then.
6. On failure, retries once, then marks the task Blocked with the reason and stops.
7. At the end of each milestone, runs the Demo and **stops for your acceptance**.
8. With commit permission (asked once; `auto` implies it): one branch and one PR per milestone, stacked (`plan/<slug>/m1` → base, `m2` → `m1`), one `M1/T2 - <Do>` commit per task. The PR opens as a draft at the first commit with an outcome-first body (requirements, tasks with evidence, Demo) and is marked ready when the Demo passes.

**Auto mode** (`auto`) is for when you planned deeply and want to hand off the rest. The runner commits, pushes, and opens milestone PRs without asking, and continues past a milestone whose Demo passes, logging it as awaiting your acceptance. It still stops on an open decision, a second failure, a Verify it cannot run, or out-of-scope work. It never merges or deploys: you review the PRs at the end.

Rerunning the same command resumes from the plan's Status column and the milestone branch. It never merges or deploys.

Codex: the same loop runs one task at a time; Workflow mode is Claude Code only.

## Install

### Option A: one script, both hosts

```bash
git clone git@github.com:rajasekarm/skills.git ~/skills
cd ~/skills
./install.sh                          # all skills, user-wide, Claude Code + Codex (symlinks)
./install.sh plan-writer plan-runner  # just these skills
./install.sh <agent>                  # one agent, plus the skills it requires
./install.sh --only agents            # agents only (--only skills for skills only)
./install.sh --host codex             # only one host
```

User-wide installs are symlinks into the checkout, so `git pull` updates every host at once.

To install into a single project instead (copies, so the project stays self-contained):

```bash
cd /path/to/project
~/skills/install.sh --scope project                 # skills -> .claude/skills/, .agents/skills/; agents -> .claude/agents/, .codex/agents/
~/skills/install.sh --scope project --host claude   # only Claude Code
```

Other flags: `--copy` / `--link` to override the default mode, `--force` to replace an existing install, `--uninstall` to remove, `--dry-run` to preview. Honors `CLAUDE_CONFIG_DIR` and `CODEX_HOME`.

### Option B: Claude Code plugin marketplace

```text
/plugin marketplace add rajasekarm/skills
/plugin install plan-writer@rajasekarm-skills
/plugin install plan-runner@rajasekarm-skills
```

Update with `/plugin update <skill>@rajasekarm-skills`.

### Option C: Codex built-in skill installer

In a Codex session:

```text
$skill-installer install plan-writer from rajasekarm/skills
$skill-installer install plan-runner from rajasekarm/skills
```

## Where skills land

| Host | User-wide | Project |
| --- | --- | --- |
| Claude Code | `~/.claude/skills/<skill>/` | `.claude/skills/<skill>/` |
| Codex | `~/.codex/skills/<skill>/` | `.agents/skills/<skill>/` |
| Claude Code agents | `~/.claude/agents/<agent>.md` | `.claude/agents/<agent>.md` |
| Codex agents | `~/.codex/agents/<agent>.toml` | `.codex/agents/<agent>.toml` |

Both hosts read every installed skill's `name` and `description` and load the full `SKILL.md` only when a request matches, so keep descriptions specific about *when* to use a skill.

## Skill layout

```text
<skill-name>/
  SKILL.md                     # frontmatter (name, description) + instructions; read by both hosts
  .claude-plugin/plugin.json   # Claude Code plugin manifest ("skills": ["./"])
  agents/openai.yaml           # Codex UI metadata (display name, default prompt)
  assets/                      # templates the skill fills in
  references/                  # longer docs loaded on demand
```

## Adding a new skill

1. Create `<skill-name>/SKILL.md` with `name:` matching the folder and a description that says when to use it.
2. Add `<skill-name>/.claude-plugin/plugin.json` (copy from `plan-writer` and change the name/description).
3. Add `<skill-name>/agents/openai.yaml` for Codex's picker.
4. Add an entry to `.claude-plugin/marketplace.json` and the table above.
5. Validate: `claude plugin validate .` and `claude plugin validate <skill-name>`.

`install.sh` discovers skills automatically, so no changes there.

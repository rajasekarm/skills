# {{plan_title}}

## Goal

{{one_sentence_user_outcome}}

## Context

Input ({{source}}): "{{input_quoted}}". Already works: {{existing_behavior}} (`{{source_file}}:{{line}}`). Out of scope: {{exclusions}}.

## Requirements

- R1: As a {{who}}, I want {{what}}, so that {{why}}
  - {{user_does_x}} → {{user_sees_y}}
- R2: As a {{who}}, I want {{what}}, so that {{why}}

## Graph

M1/T1 → (M1/T2 ∥ M1/T3) → M2/T1

**Verification:** each task is built by one agent, then checked by another using its Verify. A failure goes back for a fix a limited number of times, then the task is Blocked. Rules: `plan-runner`.

## M1: {{first_milestone_outcome}}

**Demo:** {{command_or_action}} shows {{expected_observation}}.

| Task | Do | Req | Files | Depends | Verify | Status |
| --- | --- | --- | --- | --- | --- | --- |
| T1 | {{one_reviewable_outcome}} | R1 | `{{path}}` | None | `{{focused_test_command_for_these_files}}` → {{expected_output}} | Ready |
| T2 | {{one_reviewable_outcome}} | R1 | `{{path}}` | T1 | {{action}} → {{observation}}; {{failure_case}} | Draft |
| T3 | {{one_reviewable_outcome}} | R2 | `{{path}}` (new) | T1 | {{action}} → {{observation}} | Draft |

### M1/T2 notes

- **Contract:** {{interface_or_format_other_tasks_rely_on}}
- **Approach:** {{chosen_design}} because {{reason}}.
- **Reuse:** `{{existing_function}}` in `{{source_file}}:{{line}}`.
- **Edge cases:** {{cases_that_must_work}}
- **Open:** {{unresolved_decision}}. T2 stays Draft until decided.

## M2: {{second_milestone_outcome}}

**Demo:** {{command_or_action}} shows {{expected_observation}}.

| Task | Do | Req | Files | Depends | Verify | Status |
| --- | --- | --- | --- | --- | --- | --- |
| T1 | {{integrate_or_expose_result}} | R1, R2 | `{{path}}` | M1/T2, M1/T3 | {{end_to_end_check}} | Draft |

## Done when

- [ ] M1 and M2 demos pass and are accepted.
- [ ] R1 {{testable_behavior}}
- [ ] R2 {{testable_behavior}}

## Decisions

- D1: {{decision}} because {{reason}}.

## Open questions

- {{question}} (Open, requester): blocks R2, M1/T2.

## Progress

- Not started

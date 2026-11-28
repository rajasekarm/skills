# Requirement cases checklist

Use this for non-trivial requirements. In `plan.md`, list a case under its requirement only if it changes behavior or needs its own check.

Cover all four categories every time. For each category, list concrete cases, not generic labels. "User enters an invalid email" is too vague; "Email is present but has no domain (`a@`)" is a case. For each case, give the expected behavior if it is known, or `?` if it is not.

**Happy and alternate paths**
- The main flow from trigger to outcome.
- Valid variations: different roles, optional inputs present or absent, multiple items instead of one, different entry points into the same behavior.

**Negative and error cases**
- Invalid or malformed input.
- Missing permission or wrong role; acting on a resource the actor does not own.
- Failure of a dependency (database, downstream service, third-party API, queue): timeouts, errors, partial responses.
- The action is repeated, cancelled midway, or retried after failure.
- The resource is in an unexpected state (deleted, archived, locked, already processed).

**Data cases**
- Empty, null, and missing values for each relevant field.
- Boundary values: zero, one, the maximum, just over the maximum.
- Very large inputs or result sets (pagination, size limits, memory).
- Duplicates, and records that differ only by case or whitespace.
- Unicode, special characters, very long strings.
- Legacy or migrated data that predates current validations.
- Time zones, date boundaries, and clock differences, if time is involved.

**Non-functional cases**
- Scale and performance: expected volume, latency expectations, hot paths.
- Concurrency: two actors or two jobs acting on the same record at once.
- Idempotency: what happens if the same request or event arrives twice.
- Security and privacy: data exposure, access across tenants, injection, logging of sensitive fields.
- Backward compatibility: existing clients, APIs, stored data, and feature flags.
- Observability: what must be logged or measured to know the feature works in production.

Skip a category item only when it clearly cannot apply, and say why in one line (for example: "Time zones: not applicable, no dates involved").


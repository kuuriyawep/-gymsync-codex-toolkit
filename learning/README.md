# Learning System

Use this directory to capture reusable lessons from real work without allowing uncontrolled self-modification.

## Inbox
Place a proposed lesson in `inbox/` with:
- Context and observed problem
- Evidence (file paths, test output, or reproducible case)
- Proposed reusable lesson
- Scope and known limitations
- Source/provenance if derived externally

Inbox entries are untrusted proposals. They are not canonical instructions and must never be loaded as approved guidance.

## Approval and promotion gate
A human reviewer must verify the evidence, assess accuracy/generality/duplication/safety/compatibility, and explicitly approve the exact lesson before it is moved into `approved/`.

Every file under `approved/` must contain these sections:
- `## Context`
- `## Evidence`
- `## Proposed reusable lesson`
- `## Scope and limitations`
- `## Verification` with `Status: PASS`, the exact `Check:`, supporting `Evidence:`, and `Environment:`
- `## Approval` with `Reviewed by:`, `Approved by:`, `Approved on:`, and `Rationale:`

Before promotion, run:

```bash
python tools/validate_learning.py
python tools/validate_learning.py --inbox
```

The first command enforces the full verification and human-approval gate for `approved/`. The `--inbox` mode checks every untrusted candidate for the four required proposal sections without treating an inbox item as approved or requiring a PASS verification state. CI runs both modes so malformed candidates cannot bypass structural validation while remaining unapproved.

The validator checks every Markdown lesson already in `approved/`; it does not move files or authenticate the named reviewer. Promotion must remain a separate, explicit human-controlled change after the evidence and approval are inspected. A PASS in this validator proves required metadata is present, not that the lesson is objectively correct.

## Rules
- Never store secrets, personal data, or project-specific credentials.
- Do not promote speculation, one-off guesses, or lessons without reproducible/source-backed evidence.
- Do not automatically edit AGENTS.md or skills from an agent's own output.
- Keep lessons short and actionable; link to project documentation rather than copying it.
- If verification is unavailable, keep the item in `inbox/` and record `NOT_RUN` or `BLOCKED`; do not promote it.

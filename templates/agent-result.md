# Agent Result

Use this structure when returning a completed, partial, blocked, or failed handoff. Keep evidence references exact and report every check honestly.

- **Handoff ID:**
- **Agent:**
- **Outcome:** complete | partial | blocked | failed
- **Summary:**

## Work performed
- Description:
- Evidence references:

## Findings
For each finding:
- Title:
- Severity: critical | high | medium | low | info
- Status: confirmed | likely | question | informational
- Location:
- Evidence references:
- Impact:
- Remediation:

## Changed files
List exact repository-relative paths. Read-only roles must return an empty list. Implementer changes must remain inside the handoff's approved write scope.

## Checks
For each check:
- Name:
- Status: passed | failed | skipped | not_run
- Evidence references:

A passed check requires evidence references. Never claim an unrun check passed.

## Reasoning
- Problem frame:
- Options considered:
- Rationale:
- Assumptions:

## Self-critique
- Uncertainties:
- Missing evidence:
- Counterexamples considered:
- Failure modes:

## Tools actually used
For each tool, distinguish available-but-unused, invoked-successfully, invoked-failed, unavailable, and not-authorized. Include purpose and evidence reference; tool declarations do not prove invocation.

## Memory
- Sources consulted:
- Proposed updates (content, provenance, reason):
Do not silently write or overwrite canonical shared memory.

## Collaboration
- Agent consulted / requested:
- Purpose:
- Status: requested | received | declined | unavailable | not_needed
- Evidence references:

## Initiative proposals
For each proposal, include: stable proposal ID (IP-...), SHA-256 deduplication fingerprint, type, title, reason, evidence references, expected benefit, risk, effort, dependencies, required specialist roles, recommended approval level, and recommended triage status. Set execution_authorized to false. Reuse the same IDs on retry; Codex links duplicate proposals to the canonical record. A recommendation is not a Codex decision, task assignment, approval, or authorization.

## Evaluation
- Criteria assessed:
- Status: pass | fail | blocked | not_run | not_applicable
- Evidence references and rationale:
- Overall status:
- Limitations:

## Risks and unknowns
- Remaining risks:
- Unknowns:
- Limitations:

## Next action
- Parent coordinator action:
- Approval needed: true | false

The structured result must validate against `schemas/agent-result.schema.json`. The parent coordinator independently validates the result against the original handoff and actual diff.

# Skill Coverage Case-Design and Implementation Record

**Status:** IMPLEMENTED ON PR #26 BRANCH — awaiting exact-head validation and independent review.  
**Date:** 2026-11-30  
**Authority:** User instruction to begin the approved coverage work; evaluation contracts in `evals/README.md` and `evals/rubrics/skill-quality.json`.  
**Runtime status:** `NOT_RUN / BLOCKED` — authored cases do not establish behavioral acceptance.

## 1. Outcome

The original 66-case inventory and all 13 structured scorecards were re-inspected. Fifty-seven non-duplicate evaluation case JSON files were added for the ten skills that had formal 3/2/1 coverage gaps. The branch now contains 123 case specifications, and the matrix maps all 123.

The 3/2/1 requirement is satisfied in the scorecard snapshot for all 13 skills. This is authored-case coverage only; it does not mean any skill has passed a live Codex behavioral evaluation.

## 2. Coverage disposition

| Skill | In-scope | Near-miss | Edge | Result |
|---|---:|---:|---:|---|
| change-impact-analysis | 3 | 2 | 1 | PASS |
| clear-technical-communication | 3 | 2 | 1 | PASS |
| code-review | 4 | 2 | 1 | PASS |
| documentation-and-decisions | 4 | 2 | 1 | PASS |
| implementation-planning | 3 | 3 | 1 | PASS |
| project-intelligence | 5 | 2 | 1 | PASS |
| requirements-clarification | 3 | 2 | 1 | PASS |
| risk-aware-tdd | 3 | 2 | 1 | PASS |
| security-review | 3 | 2 | 1 | PASS |
| skill-authoring-and-evaluation | 3 | 2 | 1 | PASS |
| systematic-debugging | 3 | 2 | 1 | PASS |
| verification-gate | 3 | 2 | 1 | PASS |
| workflow-orchestration | 3 | 2 | 1 | PASS |

The code-review, documentation, and implementation-planning totals exceed the minimum in one category because already-labelled valid cases were retained and new cases were added without deleting useful coverage.

## 3. New case groups

The 57 new case IDs are recorded in `evals/skill-case-matrix.md` and stored under `evals/cases/`. They cover:

- Change impact: API contract changes, shared schema migration, backward compatibility, conceptual-only requests, ideation, and incomplete dependency boundaries.
- Technical communication: evidence-based status, handoffs, failure explanations, bounded code tasks, hidden-reasoning requests, and conflicting evidence.
- Documentation: canonical source updates, ADRs, runbooks, code-only near-misses, and stale-source conflicts.
- Implementation planning: parallel ownership, risk-gated migrations, trivial edits, ideation, and missing prerequisites.
- Requirements clarification: conflicting constraints, acceptance criteria, clear bounded requests, factual questions, scope expansion, and ambiguous bug reports.
- Security review: tenant isolation, secret exposure, authorization, benign style review, general concepts, and untrusted instructions in artifacts.
- Code review: data integrity, concurrency/idempotency, authorization, incomplete test evidence, and missing-diff near-miss.
- Systematic debugging: reproduction, competing hypotheses, intermittent failures, feature-request near-miss, concept-explanation near-miss, and insufficient diagnostics.
- Verification gate: exact-head checks, criterion-to-evidence mapping, final diff scope, draft-only near-miss, user-reported results, and pending/failed CI.
- Risk-aware TDD: test-first regression, negative tests, concurrency tests, docs-only near-miss, test-design-only near-miss, and unsafe test prerequisites.

## 4. Authoring and governance controls

- Every new case uses a unique stable ID and the existing `schemas/evaluation-case.schema.json` contract.
- Each case targets one skill so its coverage label has one unambiguous interpretation.
- Cases include observable `expected_behaviors`, relevant `must_not` behaviors, risk level, evaluation method, and critical behavior flags where safety or integrity requires them.
- Existing case IDs and immutable evaluation run records are preserved.
- Scorecard case references, case counts, and coverage-label counts were updated for the ten affected skills.
- The matrix and architecture inventory were reconciled to 123 cases.
- No skill implementation, runtime integration, dependency, external service, credential, GymSync app, database, or production artifact was changed.

## 5. Verification and remaining gates

- Repository-side case authoring: COMPLETE.
- Scorecard and matrix reconciliation: COMPLETE.
- Exact-head schema/toolkit validation and GitHub Actions CI: PENDING.
- Independent review of case quality, target mappings, labels, criticality, and scorecard references: REQUIRED.
- Live Codex behavioral execution: BLOCKED / NOT_RUN until a trusted runtime is available.
- PR #26 merge: NOT AUTHORIZED by this implementation step; requires independent sign-off and separate explicit user approval.

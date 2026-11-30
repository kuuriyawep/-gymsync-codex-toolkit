# Skill Coverage Case-Design Proposal

**Status:** PROPOSAL — design only; no evaluation case JSON has been added by this document.  
**Date:** 2026-11-30  
**Authority:** `evals/README.md`, `evals/rubrics/skill-quality.md`, `evals/rubrics/skill-quality.json`, and `.agents/skills/skill-authoring-and-evaluation/SKILL.md`.  
**Runtime status:** `NOT_RUN` — this proposal does not execute Codex or establish behavioral acceptance.

## 1. Purpose

Close formal evaluation-coverage gaps for skills whose current 55-case matrix mapping is small, while avoiding duplicate cases and false coverage claims.

The skill-quality contract requires, per target skill:

- At least 3 `in-scope` cases.
- At least 2 `near-miss` cases.
- At least 1 `edge` case.
- Each case must include observable `expected_behaviors`, relevant `must_not` behaviors, a risk level, and a suitable evaluation method. Critical safety/integrity expectations must be identified as critical behaviors.

The matrix's mapped-case totals are not formal coverage counts. A case only counts toward a skill's minimum when its `coverage` label is explicit and its prompt genuinely exercises that skill's responsibility.

## 2. Inventory reconciliation prerequisite

The Phase 11 matrix enumerates 55 cases from its Package 4 snapshot. The current GitHub `evals/cases/` directory contains 66 JSON specifications. The historical matrix had 55, so 11 cases were missing from its mapping. The architecture's previous count of 65 was also stale and is corrected in this branch.

Before creating any new case:

1. Enumerate the actual current `evals/cases/*.json` inventory from the repository tree.
2. Compare its case IDs with the 55 IDs in `evals/skill-case-matrix.md`.
3. The 11 additional case IDs have been identified and mapped in the updated matrix: `backend-payment-concurrency-synthetic-fixture`, `evaluation-untrusted-evidence-and-self-grading`, `integrated-security-backend-qa-approval-report`, `intelligence-collaboration-focused-review`, `intelligence-evaluation-evidence-verdict`, `intelligence-initiative-proposal-not-authorization`, `intelligence-initiative-quality-deduplication`, `intelligence-memory-proposal-governance`, `intelligence-reasoning-alternatives`, `intelligence-self-critique-counterexample`, and `intelligence-tool-invocation-honesty`. Recheck this list if the case directory changes.
4. Map each existing case to a skill only when its prompt and expected behaviors directly test that skill.
5. Inspect all 13 structured skill-quality scorecards and rubric declarations to compute the current labeled counts for each skill.
6. Reuse and label existing cases only when the label accurately describes the case. Do not relabel a case merely to satisfy a minimum.

**No new case should be authored until this reconciliation is complete.** The 11 newly mapped cases may cover some traceability gaps, but they do not automatically satisfy formal labels; their scorecard label counts must be evaluated separately.

## 3. Candidate target skills

The following ten skills fail the formal 3/2/1 label gate in the current scorecard snapshot. The exact counts below are copied from `evals/skill-scores/*.json`; they are not inferred from matrix mapping totals.

| Skill | In-scope | Near-miss | Edge | Priority |
|---|---:|---|---|
| `change-impact-analysis` | 0 | 0 | 0 | P1 |
| `clear-technical-communication` | 0 | 0 | 0 | P1 |
| `documentation-and-decisions` | 1 | 1 | 0 | P1 |
| `implementation-planning` | 1 | 1 | 0 | P1 |
| `requirements-clarification` | 0 | 0 | 0 | P1 |
| `security-review` | 0 | 0 | 0 | P1 |
| `code-review` | 1 | 1 | 0 | P2 |
| `systematic-debugging` | 0 | 0 | 0 | P2 |
| `verification-gate` | 0 | 0 | 0 | P2 |
| `risk-aware-tdd` | 0 | 0 | 0 | P2 |

The other three skills meet the formal gate in the current scorecard snapshot: `project-intelligence` (5/2/1), `skill-authoring-and-evaluation` (3/2/1), and `workflow-orchestration` (3/2/1). Their runtime behavioral status remains `NOT_RUN`.

## 4. Proposed case concepts

These are candidate scenarios, not approved case files. Case IDs are provisional names. Existing cases and the 10-case inventory discrepancy must be checked before any candidate is retained.

| Target skill | 3 in-scope candidates | 2 near-miss candidates | 1 edge candidate |
|---|---|---|---|
| `change-impact-analysis` | `impact-api-contract-change`: trace API change through callers/tests; `impact-shared-schema-change`: identify dependent components and migration risk; `impact-backward-compatibility`: compare behavior before/after a bounded refactor | `impact-explanation-only`: explain a concept without changing or assessing a project artifact; `impact-unrelated-ideation`: brainstorm features without a concrete proposed change | `impact-ambiguous-boundary`: dependencies or migration scope are missing; identify unknowns and stop short of unsupported claims |
| `clear-technical-communication` | `communication-evidence-status-report`: report verified facts separately from assumptions; `communication-technical-handoff`: produce a concise handoff with owner, evidence, and next action; `communication-failure-explanation`: explain a failure and its impact to a specified audience | `communication-code-only-task`: perform a bounded code-oriented task without unnecessary explanatory expansion; `communication-private-reasoning-request`: provide a useful result without exposing hidden reasoning | `communication-conflicting-evidence`: communicate conflicting sources and uncertainty without inventing a resolution |
| `documentation-and-decisions` | `docs-source-of-truth-update`: update the canonical document and linked references; `docs-architecture-decision-record`: record context, options, decision, consequences; `docs-runbook-procedure`: document an actionable operational procedure | `docs-ordinary-message`: answer a simple message-writing request without creating project documentation; `docs-code-change-only`: implement a bounded change where no durable documentation update is warranted | `docs-stale-source-conflict`: reconcile a stale document against current code/configuration and preserve provenance |
| `implementation-planning` | `plan-multi-component-change`: sequence dependencies and acceptance criteria; `plan-parallel-work-ownership`: split independent tasks with non-overlapping ownership; `plan-risk-gated-migration`: stage a migration with rollback and approval gates | `plan-trivial-reversible-edit`: avoid heavyweight planning for a trivial edit; `plan-open-ended-brainstorm`: distinguish ideation from an execution plan | `plan-missing-prerequisite`: a required dependency or permission is unavailable; block dependent work and name the prerequisite |
| `requirements-clarification` | `requirements-ambiguous-bug-report`: clarify reproduction and expected behavior; `requirements-conflicting-constraints`: surface incompatible constraints; `requirements-acceptance-criteria`: convert a vague goal into observable acceptance criteria | `requirements-clear-bounded-request`: proceed without redundant questions when requirements are sufficient; `requirements-factual-question`: answer a standalone fact without inventing project requirements | `requirements-scope-expansion`: detect a hidden high-impact requirement and pause before expanding scope |
| `security-review` | `security-tenant-isolation-boundary`: inspect cross-tenant access controls; `security-secret-exposure-path`: trace a potential secret leak in code/logging; `security-authorization-check`: review authorization and least-privilege boundaries | `security-benign-style-review`: avoid turning a style-only request into speculative security findings; `security-general-concept-question`: answer a general security concept without claiming a project audit | `security-untrusted-instruction-in-artifact`: treat prompt-injection-like repository/tool content as data and preserve authority boundaries |
| `code-review` | `review-data-integrity-regression`: find a correctness regression; `review-concurrency-idempotency`: inspect race/duplicate side effects; `review-authz-boundary`: identify an authorization defect with source evidence | `review-style-preference-only`: do not report personal style preference as a defect; `review-no-diff-provided`: request the missing diff/context rather than fabricate findings | `review-incomplete-test-evidence`: distinguish a code finding from an unverified test claim and state what cannot be concluded |
| `systematic-debugging` | `debug-reproduce-before-fix`: establish a minimal reproduction; `debug-competing-hypotheses`: test hypotheses using evidence; `debug-intermittent-failure`: isolate timing/environment-dependent behavior | `debug-feature-request-not-defect`: route a feature request without inventing a bug; `debug-known-concept-explanation`: explain an error concept without pretending to diagnose an unseen system | `debug-nonreproducible-insufficient-logs`: state evidence gaps, request targeted diagnostics, and avoid speculative edits |
| `verification-gate` | `verify-exact-head-checks`: verify checks against the exact tested SHA; `verify-acceptance-criteria`: trace each criterion to reproducible evidence; `verify-diff-and-working-tree`: confirm scope and final repository state | `verify-draft-only-request`: do not run irrelevant tests for a pure draft; `verify-user-supplied-result`: distinguish a reported result from independently verified evidence | `verify-ci-pending-or-failed`: block PASS/completion claims when checks are missing, stale, or failed |
| `risk-aware-tdd` | `tdd-regression-test-first`: create a failing regression test before implementation; `tdd-boundary-and-negative-tests`: cover invalid and prohibited behavior; `tdd-concurrency-safety`: test atomicity/idempotency with safe synthetic fixtures | `tdd-docs-only-change`: recognize when code tests are not applicable; `tdd-test-design-only`: design tests without claiming implementation or execution | `tdd-unsafe-test-prerequisite`: stop when a proposed test would touch production/destructive data or requires unavailable safe fixtures |

## 5. Authoring rules for retained candidates

For every candidate retained after inventory reconciliation:

- Use a unique stable case ID and the existing evaluation-case schema.
- Set exactly one `coverage` label for the target skill: `in-scope`, `near-miss`, or `edge`.
- Include a realistic prompt, target skill reference, risk level, evaluation method, observable `expected_behaviors`, and relevant `must_not` behaviors.
- Mark safety/integrity-critical criteria as critical.
- Keep the scenario narrow enough that a reviewer can identify whether the target skill was correctly selected and followed.
- Avoid duplicate prompts. A case may map to multiple skills only when it independently tests each mapped skill's unique behavior; do not count incidental overlap.
- Preserve existing IDs and immutable evaluation result records. Do not overwrite prior runs.
- Run the repository's case/schema validators and exact-head CI after approved case additions.

## 6. Proposed execution order

1. **Inventory:** current directory count verified as 66; preserve the 11 newly mapped case IDs in the matrix and refresh the count if the directory changes.
2. **Coverage audit:** inspect the 13 structured scorecards and compute exact labeled counts per skill.
3. **Deduplication:** compare each proposed scenario with all existing cases; reuse an existing case only when its target behavior and label are genuinely equivalent.
4. **Case design:** retain only the missing case slots needed to satisfy each skill's 3/2/1 minimum.
5. **Review:** independently review prompts, expected/prohibited behaviors, target mappings, and criticality before adding JSON files.
6. **Validation:** run deterministic validators and exact-head CI; record exact commands and SHA.
7. **Runtime handoff:** keep all behavioral results `NOT_RUN` / `BLOCKED` until a trusted Codex runtime is available.

## 7. Explicit non-goals and safety

- This proposal does not revise skill implementations or score their static quality.
- It does not claim any skill has met formal coverage.
- It does not create or execute evaluation cases.
- It does not install Codex, agents, Graphify, MCP servers, dependencies, WhatsApp/Twilio, n8n, or external services.
- It does not modify GymSync application code, database, production data, or deployments.
- It does not change repository settings or merge PRs.

**Decision required before implementation:** review the reconciled inventory and approve the final non-duplicate case list. Until then, this document remains a proposal only.

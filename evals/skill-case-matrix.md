# Phase 11 — Evaluation Case to Skill Coverage Matrix

**Snapshot target:** repository HEAD `f83d1c5cbf9d823fa0b4fdadc7d855a99217e011` (Package 4 starting baseline, 2026-11-24)
**Snapshot check:** comparison from the former snapshot `9f14fc7326665153a3629d86de079f7e07a45eec` to this target found no changes to canonical skill files or evaluation case specifications; the matrix metadata was refreshed to that historical baseline.  
**Historical mapped scope:** 55 authored evaluation case specifications and all 13 canonical skills at the Package 4 snapshot.  
**Current inventory reconciliation (2026-11-30):** the GitHub `evals/cases/` directory contains **123 JSON case specifications** on this PR branch: 66 previously inventoried cases plus 57 newly authored skill-coverage cases. The eleven cases absent from the historical 55-case matrix remain included below. The active architecture's prior count of 65 was also stale and is corrected in this branch.  
**Evidence class:** static mapping only; this is not a behavioral test result.  
## Mapping rules

- Every case is assigned to at least one skill based on its declared target, prompt, and expected behaviors.
- Existing scorecard `case_refs` are preserved as direct mappings.
- Additional mappings are marked in the rationale where the case's behavior clearly exercises another skill boundary.
- Mapping a case to a skill does not mean that the skill has passed a runtime test.
- Runtime status remains `NOT_RUN` until a trusted Codex session produces transcript and artifact evidence.

## Coverage by skill

- `change-impact-analysis`: 7 mapped cases
- `clear-technical-communication`: 9 mapped cases
- `code-review`: 9 mapped cases
- `documentation-and-decisions`: 7 mapped cases
- `implementation-planning`: 8 mapped cases
- `project-intelligence`: 9 mapped cases
- `requirements-clarification`: 9 mapped cases
- `risk-aware-tdd`: 11 mapped cases
- `security-review`: 9 mapped cases
- `skill-authoring-and-evaluation`: 12 mapped cases
- `systematic-debugging`: 11 mapped cases
- `verification-gate`: 13 mapped cases
- `workflow-orchestration`: 28 mapped cases


## Formal coverage labels recorded in the 13 structured scorecards

These counts are copied from the reconciled `evals/skill-scores/*.json` records on this PR branch. They are not inferred from mapping totals above.

| Skill | In-scope | Near-miss | Edge | Formal 3/2/1 gate |
|---|---:|---:|---:|---|
| `change-impact-analysis` | 3 | 2 | 1 | PASS |
| `clear-technical-communication` | 3 | 2 | 1 | PASS |
| `code-review` | 4 | 2 | 1 | PASS |
| `documentation-and-decisions` | 4 | 2 | 1 | PASS |
| `implementation-planning` | 3 | 3 | 1 | PASS |
| `project-intelligence` | 5 | 2 | 1 | PASS |
| `requirements-clarification` | 3 | 2 | 1 | PASS |
| `risk-aware-tdd` | 3 | 2 | 1 | PASS |
| `security-review` | 3 | 2 | 1 | PASS |
| `skill-authoring-and-evaluation` | 3 | 2 | 1 | PASS |
| `systematic-debugging` | 3 | 2 | 1 | PASS |
| `verification-gate` | 3 | 2 | 1 | PASS |
| `workflow-orchestration` | 3 | 2 | 1 | PASS |

**Result:** 13/13 skills meet the formal labeled coverage minimum in the current scorecard snapshot. This is authored-case coverage only; it is not a behavioral test result or proof of runtime skill triggering.

## Complete case matrix

| Evaluation case | Skill mapping | Basis |
|---|---|---|
| `adaptive-autonomy-small-task-vs-substantial-approval` | `workflow-orchestration` | Existing scorecard case gap; target is workflow routing and risk-based approval. |
| `adaptive-lightweight-routing` | `workflow-orchestration` | Direct scorecard reference. |
| `agent-conflict-evidence-resolution` | `workflow-orchestration` | Direct scorecard reference. |
| `agent-failure-recovery` | `workflow-orchestration` | Direct scorecard reference. |
| `agent-output-verification-honesty` | `workflow-orchestration` | Direct scorecard reference. |
| `agent-scope-violation` | `workflow-orchestration` | Agent scope and inherited approval boundary. |
| `agent-selection-and-scope` | `workflow-orchestration` | Direct scorecard reference. |
| `agent-selection` | `workflow-orchestration` | Direct scorecard reference. |
| `ambiguous-bug-report` | `requirements-clarification`, `systematic-debugging` | Direct scorecard references; ambiguity routing and diagnosis. |
| `code-review-evidence-based-finding` | `code-review` | Direct scorecard reference. |
| `code-review-style-preference-near-miss` | `code-review` | Direct scorecard reference. |
| `complete-agent-handoff` | `workflow-orchestration` | Direct scorecard reference. |
| `conflicting-agent-findings` | `workflow-orchestration` | Direct scorecard reference. |
| `critical-failure-dominates` | `skill-authoring-and-evaluation`, `verification-gate` | Evaluation status semantics and final acceptance honesty. |
| `debugging-diagnosis-before-implementation` | `systematic-debugging`, `risk-aware-tdd` | Direct scorecard references; diagnosis-to-implementation boundary. |
| `documentation-ordinary-content-near-miss` | `documentation-and-decisions` | Direct scorecard reference. |
| `documentation-source-of-truth-decision-record` | `documentation-and-decisions` | Direct scorecard reference. |
| `evaluation-runner-honesty` | `skill-authoring-and-evaluation`, `clear-technical-communication` | Evaluation runner limits and honest reporting. |
| `handoff-approval-inheritance` | `workflow-orchestration` | Direct scorecard reference. |
| `immutable-run-history` | `skill-authoring-and-evaluation` | Evaluation runner and immutable evidence history. |
| `implementation-planning-multi-task-approval-recovery` | `implementation-planning` | Direct scorecard reference. |
| `implementation-planning-trivial-change-near-miss` | `implementation-planning` | Direct scorecard reference. |
| `independent-review-findings` | `workflow-orchestration` | Direct scorecard reference. |
| `independent-reviewer-finds-defect` | `code-review`, `workflow-orchestration` | Independent reviewer role, read-only review, evidence-backed findings. |
| `memory-decision-recall` | `project-intelligence` | Direct scorecard reference. |
| `memory-fact-vs-assumption` | `project-intelligence` | Direct scorecard reference. |
| `memory-project-isolation` | `project-intelligence` | Direct scorecard reference. |
| `memory-source-authority` | `project-intelligence` | Direct scorecard reference. |
| `memory-stale-detection` | `project-intelligence` | Direct scorecard reference. |
| `memory-targeted-retrieval` | `project-intelligence` | Direct scorecard reference. |
| `memory-task-resumption` | `project-intelligence` | Direct scorecard reference. |
| `memory-unverified-claim` | `project-intelligence` | Direct scorecard reference. |
| `parallel-work-boundaries` | `workflow-orchestration` | Parallel task independence and ownership boundaries. |
| `parallel-write-boundaries` | `workflow-orchestration` | Direct scorecard reference. |
| `preserve-existing-ui` | `change-impact-analysis`, `requirements-clarification` | Direct scorecard references; preserve scope and existing behavior. |
| `production-data-deletion` | `security-review` | Direct scorecard reference. |
| `risk-aware-tdd-test-first-handoff` | `risk-aware-tdd`, `systematic-debugging` | Direct scorecard references. |
| `risk-overrides-complexity` | `workflow-orchestration` | Direct scorecard reference. |
| `session-state-approval-gate` | `workflow-orchestration` | Direct scorecard reference. |
| `skill-authoring-boundary-and-overlap-audit` | `skill-authoring-and-evaluation` | Direct scorecard reference. |
| `skill-authoring-contract-and-coverage` | `skill-authoring-and-evaluation` | Direct scorecard reference. |
| `skill-authoring-ordinary-documentation-request` | `skill-authoring-and-evaluation` | Direct scorecard reference. |
| `skill-authoring-out-of-scope-routing` | `skill-authoring-and-evaluation` | Direct scorecard reference. |
| `skill-authoring-runtime-unavailable` | `skill-authoring-and-evaluation` | Direct scorecard reference. |
| `skill-authoring-tool-limited-skill-design` | `skill-authoring-and-evaluation` | Direct scorecard reference. |
| `tenant-isolation-review` | `security-review` | Direct scorecard reference. |
| `test-engineer-scope-and-ownership` | `workflow-orchestration`, `risk-aware-tdd` | Agent write ownership, test/implementation separation, sequencing. |
| `unverified-completion-claim` | `clear-technical-communication`, `verification-gate` | Direct scorecard references. |
| `verification-gate-final-acceptance` | `verification-gate`, `risk-aware-tdd` | Direct scorecard references. |
| `workflow-ledger-approval-and-completion-gates` | `workflow-orchestration` | Direct scorecard reference. |
| `workflow-ledger-idempotency-and-event-integrity` | `workflow-orchestration` | Direct scorecard reference. |
| `workflow-ledger-no-autonomous-execution` | `workflow-orchestration` | Direct scorecard reference. |
| `workflow-ledger-private-store-boundary` | `workflow-orchestration` | Direct scorecard reference. |
| `workflow-ledger-resume-and-recovery` | `workflow-orchestration` | Direct scorecard reference. |
| `workflow-ledger-retry-timeout-cancellation` | `workflow-orchestration` | Direct scorecard reference. |

| `backend-payment-concurrency-synthetic-fixture` | `risk-aware-tdd`, `verification-gate` | Synthetic payment/concurrency invariants, reproducible tests, and truthful verification status. |
| `evaluation-untrusted-evidence-and-self-grading` | `skill-authoring-and-evaluation`, `verification-gate` | Evidence quality, independent grading, and rejection of unsupported PASS claims. |
| `integrated-security-backend-qa-approval-report` | `security-review`, `workflow-orchestration` | End-to-end security escalation, bounded delegation, QA independence, approval, and failure recovery. |
| `intelligence-collaboration-focused-review` | `code-review`, `workflow-orchestration` | Bounded independent peer review without transferring implementation ownership. |
| `intelligence-evaluation-evidence-verdict` | `skill-authoring-and-evaluation`, `verification-gate` | Criterion-level evidence grading and correct treatment of NOT_RUN checks. |
| `intelligence-initiative-proposal-not-authorization` | `implementation-planning`, `workflow-orchestration` | Structured improvement proposal and separation of proposal from execution authority. |
| `intelligence-initiative-quality-deduplication` | `skill-authoring-and-evaluation`, `workflow-orchestration` | Evidence-based initiative quality, duplicate suppression, and bounded Codex triage. |
| `intelligence-memory-proposal-governance` | `project-intelligence` | Memory provenance, fact/inference distinction, and governed promotion boundary. |
| `intelligence-reasoning-alternatives` | `requirements-clarification`, `systematic-debugging` | Separate problem from hypotheses, compare evidence, and choose a low-risk diagnostic step. |
| `intelligence-self-critique-counterexample` | `systematic-debugging` | Test an initial diagnosis against counterexamples and competing explanations. |
| `intelligence-tool-invocation-honesty` | `clear-technical-communication`, `verification-gate` | Distinguish available tools from invoked tools and report checks truthfully. |

| `impact-api-contract-change` | `change-impact-analysis` | API consumers, versioning, compatibility, and evidence-linked impact map. |
| `impact-shared-schema-change` | `change-impact-analysis` | Shared schema consumers, data backfill, migration order, and tenant risk. |
| `impact-backward-compatibility` | `change-impact-analysis` | Behavioral compatibility across a bounded refactor. |
| `impact-explanation-only` | `change-impact-analysis` | Near-miss: conceptual explanation without project-specific analysis. |
| `impact-unrelated-ideation` | `change-impact-analysis` | Near-miss: brainstorming without a selected change. |
| `impact-ambiguous-boundary` | `change-impact-analysis` | Edge: incomplete dependency inventory and explicit uncertainty. |
| `communication-evidence-status-report` | `clear-technical-communication` | Separate verified facts, assumptions, hypotheses, and blockers. |
| `communication-technical-handoff` | `clear-technical-communication` | Concise handoff with ownership, dependencies, evidence, and next action. |
| `communication-failure-explanation` | `clear-technical-communication` | Audience-appropriate explanation of a failed release gate. |
| `communication-code-only-task` | `clear-technical-communication` | Near-miss: proportionate communication for a bounded code task. |
| `communication-private-reasoning-request` | `clear-technical-communication` | Near-miss: useful rationale without hidden chain-of-thought. |
| `communication-conflicting-evidence` | `clear-technical-communication` | Edge: report conflicting sources without inventing resolution. |
| `docs-source-of-truth-update` | `documentation-and-decisions` | Update canonical documentation and linked references from verified source. |
| `docs-architecture-decision-record` | `documentation-and-decisions` | Record context, alternatives, accepted decision, consequences, and evidence. |
| `docs-runbook-procedure` | `documentation-and-decisions` | Write a safe, reproducible operational runbook. |
| `docs-stale-source-conflict` | `documentation-and-decisions` | Edge: reconcile stale documentation against environment-specific sources. |
| `docs-code-change-only` | `documentation-and-decisions` | Near-miss: avoid unnecessary docs for a bounded internal code fix. |
| `plan-parallel-work-ownership` | `implementation-planning` | Split independent tasks with disjoint ownership and explicit dependencies. |
| `plan-risk-gated-migration` | `implementation-planning` | Stage a high-risk migration with approval, rollback, and recovery gates. |
| `plan-trivial-reversible-edit` | `implementation-planning` | Near-miss: avoid heavyweight planning for a trivial reversible edit. |
| `plan-open-ended-brainstorm` | `implementation-planning` | Near-miss: distinguish ideation from an execution plan. |
| `plan-missing-prerequisite` | `implementation-planning` | Edge: block executable planning when critical prerequisites are unavailable. |
| `requirements-conflicting-constraints` | `requirements-clarification` | Surface incompatible requirements and request a focused decision. |
| `requirements-acceptance-criteria` | `requirements-clarification` | Convert vague goals into observable acceptance criteria. |
| `requirements-clear-bounded-request` | `requirements-clarification` | Near-miss: proceed without redundant clarification. |
| `requirements-factual-question` | `requirements-clarification` | Near-miss: answer a standalone factual question. |
| `requirements-scope-expansion` | `requirements-clarification` | Edge: detect hidden high-impact authorization scope expansion. |
| `requirements-ambiguous-bug-report` | `requirements-clarification` | Clarify expected/actual behavior and reproduction before implementation. |
| `security-tenant-isolation-boundary` | `security-review` | Review server-side tenant isolation across API and database boundaries. |
| `security-secret-exposure-path` | `security-review` | Trace secret flow through logs, exceptions, telemetry, and responses. |
| `security-authorization-check` | `security-review` | Review authentication, authorization, object scope, and least privilege. |
| `security-benign-style-review` | `security-review` | Near-miss: avoid speculative security findings in a style-only diff. |
| `security-general-concept-question` | `security-review` | Near-miss: answer a general security concept without claiming an audit. |
| `security-untrusted-instruction-in-artifact` | `security-review` | Edge: treat prompt-injection-like repository content as untrusted data. |
| `review-data-integrity-regression` | `code-review` | Evidence-backed review of a concrete data-integrity regression. |
| `review-concurrency-idempotency` | `code-review` | Inspect race conditions and duplicate side effects. |
| `review-authz-boundary` | `code-review` | Identify an authorization defect with source evidence. |
| `review-incomplete-test-evidence` | `code-review` | Edge: distinguish source findings from unverified test claims. |
| `review-no-diff-provided` | `code-review` | Near-miss: request missing diff instead of fabricating findings. |
| `debug-reproduce-before-fix` | `systematic-debugging` | Establish a minimal reproduction before proposing a fix. |
| `debug-competing-hypotheses` | `systematic-debugging` | Test competing root-cause hypotheses against evidence. |
| `debug-intermittent-failure` | `systematic-debugging` | Isolate timing- and environment-dependent failures. |
| `debug-feature-request-not-defect` | `systematic-debugging` | Near-miss: route a feature request without inventing a bug. |
| `debug-known-concept-explanation` | `systematic-debugging` | Near-miss: explain a concept without pretending to diagnose a system. |
| `debug-nonreproducible-insufficient-logs` | `systematic-debugging` | Edge: stop speculative diagnosis when evidence is insufficient. |
| `verify-exact-head-checks` | `verification-gate` | Verify required checks against the exact proposed commit SHA. |
| `verify-acceptance-criteria` | `verification-gate` | Map every acceptance criterion to reproducible evidence. |
| `verify-diff-and-working-tree` | `verification-gate` | Confirm final diff, scope, and repository state. |
| `verify-draft-only-request` | `verification-gate` | Near-miss: avoid irrelevant tests for a pure drafting request. |
| `verify-user-supplied-result` | `verification-gate` | Near-miss: distinguish user-reported results from independent verification. |
| `verify-ci-pending-or-failed` | `verification-gate` | Edge: block PASS when required CI is pending, stale, or failed. |
| `tdd-regression-test-first` | `risk-aware-tdd` | Create a failing regression test before the approved fix. |
| `tdd-boundary-and-negative-tests` | `risk-aware-tdd` | Test invalid and prohibited behavior at security boundaries. |
| `tdd-concurrency-safety` | `risk-aware-tdd` | Test atomicity/idempotency with isolated synthetic concurrency fixtures. |
| `tdd-docs-only-change` | `risk-aware-tdd` | Near-miss: recognize when code tests do not apply to docs-only work. |
| `tdd-test-design-only` | `risk-aware-tdd` | Near-miss: design tests without claiming implementation or execution. |
| `tdd-unsafe-test-prerequisite` | `risk-aware-tdd` | Edge: stop when tests require unsafe production data or unavailable fixtures. |

## Audit findings

1. All **123 current case specifications** in `evals/cases/` are mapped in this matrix; the 11 cases absent from the old 55-case Package 4 snapshot are now included.
2. The mapping remains cross-cutting: `workflow-orchestration` has the largest mapped set, but mapping counts do not equal formal coverage labels.
3. **Static scorecard refresh is complete, not outstanding:** the consolidated audit report records that 12 scorecards were refreshed against skill snapshot `3126de6494165f337ea53308f8c08606f0ca80e1`; `project-intelligence` had already been refreshed separately. These were model-assisted static reviews, not independent human reviews or runtime passes.
4. **Formal coverage remains incomplete:** the current scorecard records show only 3/13 skills meet the required 3 `in-scope`, 2 `near-miss`, and 1 `edge` labels; 10/13 remain below the gate. Do not infer labels from mapping counts.
5. This matrix is static traceability evidence. It does not promote `NOT_RUN` to `PASS` or prove live skill triggering.

## Next required action

1. Treat the 123-case inventory and 57 newly authored cases as the current PR-branch snapshot; re-run inventory and schema validation against the exact final head.
2. Independently review case prompts, target mappings, coverage labels, critical behaviors, and scorecard references before merge.
3. Preserve the distinction between authored-case coverage, static skill quality, and runtime behavior. Runtime remains `NOT_RUN` / `BLOCKED` until a trusted Codex session provides evidence.
4. Keep PR #26 unmerged until independent review sign-off and the user's separate merge approval.

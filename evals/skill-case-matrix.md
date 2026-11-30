# Phase 11 — Evaluation Case to Skill Coverage Matrix

**Snapshot target:** repository HEAD `f83d1c5cbf9d823fa0b4fdadc7d855a99217e011` (Package 4 starting baseline, 2026-11-24)
**Snapshot check:** comparison from the former snapshot `9f14fc7326665153a3629d86de079f7e07a45eec` to this target found no changes to canonical skill files or evaluation case specifications; the matrix metadata was refreshed to that historical baseline.  
**Historical mapped scope:** 55 authored evaluation case specifications and all 13 canonical skills at the Package 4 snapshot.  
**Current inventory reconciliation (2026-11-30):** the GitHub `evals/cases/` directory contains **66 JSON case specifications**. Eleven cases were absent from the historical 55-case matrix and are now added below. The active architecture's prior count of 65 was also stale and is corrected in this branch.  
**Evidence class:** static mapping only; this is not a behavioral test result.  
## Mapping rules

- Every case is assigned to at least one skill based on its declared target, prompt, and expected behaviors.
- Existing scorecard `case_refs` are preserved as direct mappings.
- Additional mappings are marked in the rationale where the case's behavior clearly exercises another skill boundary.
- Mapping a case to a skill does not mean that the skill has passed a runtime test.
- Runtime status remains `NOT_RUN` until a trusted Codex session produces transcript and artifact evidence.

## Coverage by skill

- `change-impact-analysis`: 1 mapped cases
- `clear-technical-communication`: 3 mapped cases
- `code-review`: 4 mapped cases
- `documentation-and-decisions`: 2 mapped cases
- `implementation-planning`: 3 mapped cases
- `project-intelligence`: 9 mapped cases
- `requirements-clarification`: 3 mapped cases
- `risk-aware-tdd`: 5 mapped cases
- `security-review`: 3 mapped cases
- `skill-authoring-and-evaluation`: 12 mapped cases
- `systematic-debugging`: 5 mapped cases
- `verification-gate`: 7 mapped cases
- `workflow-orchestration`: 28 mapped cases


## Formal coverage labels recorded in the 13 structured scorecards

These counts are copied from the current `evals/skill-scores/*.json` records on the base branch. They are not inferred from the mapping totals above.

| Skill | In-scope | Near-miss | Edge | Formal 3/2/1 gate |
|---|---:|---:|---:|---|
| `change-impact-analysis` | 0 | 0 | 0 | GAP |
| `clear-technical-communication` | 0 | 0 | 0 | GAP |
| `code-review` | 1 | 1 | 0 | GAP |
| `documentation-and-decisions` | 1 | 1 | 0 | GAP |
| `implementation-planning` | 1 | 1 | 0 | GAP |
| `project-intelligence` | 5 | 2 | 1 | PASS |
| `requirements-clarification` | 0 | 0 | 0 | GAP |
| `risk-aware-tdd` | 0 | 0 | 0 | GAP |
| `security-review` | 0 | 0 | 0 | GAP |
| `skill-authoring-and-evaluation` | 3 | 2 | 1 | PASS |
| `systematic-debugging` | 0 | 0 | 0 | GAP |
| `verification-gate` | 0 | 0 | 0 | GAP |
| `workflow-orchestration` | 3 | 2 | 1 | PASS |

**Result:** 3/13 skills meet the formal labeled coverage minimum in the scorecard snapshot; 10/13 do not. This is an authored-case coverage status only, not a static skill-quality verdict or runtime behavioral result.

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

## Audit findings

1. All **66 current case specifications** in `evals/cases/` are mapped in this matrix; the 11 cases absent from the old 55-case Package 4 snapshot are now included.
2. The mapping remains cross-cutting: `workflow-orchestration` has the largest mapped set, but mapping counts do not equal formal coverage labels.
3. **Static scorecard refresh is complete, not outstanding:** the consolidated audit report records that 12 scorecards were refreshed against skill snapshot `3126de6494165f337ea53308f8c08606f0ca80e1`; `project-intelligence` had already been refreshed separately. These were model-assisted static reviews, not independent human reviews or runtime passes.
4. **Formal coverage remains incomplete:** the current scorecard records show only 3/13 skills meet the required 3 `in-scope`, 2 `near-miss`, and 1 `edge` labels; 10/13 remain below the gate. Do not infer labels from mapping counts.
5. This matrix is static traceability evidence. It does not promote `NOT_RUN` to `PASS` or prove live skill triggering.

## Next required action

1. Treat the current 66-case inventory and 11 newly mapped rows as the verified repository snapshot; re-run the directory inventory when the case set changes.
2. Use the 13 scorecard label counts above as the baseline for the remaining 10 skills. Audit existing case files and scorecard refs before adding any new case.
3. Use `evals/skill-coverage-case-design-proposal.md` to retain only non-duplicate candidate cases needed to close each skill's exact label deficit.
4. Keep static quality dispositions separate from runtime behavioral statuses. Preserve runtime statuses as `NOT_RUN` / `BLOCKED` until a trusted Codex session provides evidence.

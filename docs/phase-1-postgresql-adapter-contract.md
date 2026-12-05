# Phase 1 — PostgreSQL Storage and Queue Contract

**Status:** Proposed implementation contract; not deployed or runtime-verified  
**Scope:** Repository-side design for a future PostgreSQL adapter and durable task-claim store  
**Compatibility:** Existing JSONL v1 event and snapshot records remain readable and unchanged  
**Out of scope:** Provisioning a database, adding credentials, installing a driver, deploying workers, connecting external services, or changing the GymSync application/database

## 1. Design objective

Implement PostgreSQL as a second persistence adapter behind the existing workflow domain model. Do not create a second orchestrator or duplicate the event-sourcing rules in SQL.

The current `WorkflowLedger` owns workflow validation, event hashing, state transitions, idempotency decisions, replay, and recovery. The merged `WorkflowStore` boundary owns durable I/O. PostgreSQL must preserve those responsibilities while replacing filesystem locking with database transactions and constraints.

The existing JSONL adapter remains the local/test backend. PostgreSQL is an optional future backend, not a replacement or prerequisite for local tests.

## 2. Important boundary correction

The current `WorkflowStore` protocol is an initial adapter seam, not yet a sufficient high-throughput PostgreSQL contract:

- `lock()` models a filesystem writer lock and is awkward as a database transaction abstraction.
- `read_events()` loads the entire event history for every append; this is correct for the current local ledger but creates an O(n) append path.
- `commit(event, snapshot)` does not express the expected prior sequence/hash, so a database implementation needs an explicit compare-and-append condition.
- Workflow task state is currently embedded in the workflow snapshot. Queue leases and worker ownership are not represented as a durable claim API.

Do not force PostgreSQL into the current filesystem-shaped API. Introduce a versioned transactional contract while retaining the current protocol for JSONL compatibility.

## 3. Proposed logical data model

Use PostgreSQL as the canonical durable store when that adapter is explicitly configured. Use UUID identifiers for internal event/attempt/lease records; retain the existing validated workflow and task slugs as external domain identifiers.

| Table | Purpose | Key constraints |
|---|---|---|
| `workflows` | Current workflow projection and event-chain head | PK `workflow_id`; `seq >= 1`; 64-character hash; JSONB snapshot |
| `workflow_events` | Append-only authoritative workflow event history | PK `(workflow_id, seq)`; unique `(workflow_id, idempotency_key)`; unique event UUID; FK to workflow |
| `workflow_tasks` | Queryable task projection derived from workflow events | PK `(workflow_id, task_id)`; FK to workflow; attempts bounded by max_attempts |
| `task_leases` | Current lease/claim and monotonically increasing fencing token | PK `(workflow_id, task_id)`; lease expiry; positive fencing token |
| `task_attempts` | Durable attempt history and terminal outcome evidence | unique `(workflow_id, task_id, attempt_number)`; FK to task |
| `dead_letter_tasks` | Tasks exhausted or permanently rejected for operator review | unique task identity; reason and evidence required |
| `outbox_events` | Transactional publication intent for later event delivery | unique event/dedupe key; unpublished/published metadata |

The event log is authoritative for workflow-domain transitions. `workflows` and `workflow_tasks` are projections updated in the same transaction as the event append. Lease state is operational queue state and must not rewrite historical workflow events.

Avoid storing credentials, tokens, raw secrets, or unrestricted tool output in JSONB payloads. Persist references to protected evidence instead.

## 4. Transactional append contract

The PostgreSQL adapter should expose a transaction-oriented interface conceptually equivalent to:

- `load_workflow(workflow_id) -> WorkflowState | None`: return the current snapshot and event-chain head without loading the full event history.
- `append_event(workflow_id, expected_seq, expected_hash, event, snapshot) -> AppendResult`: append only if the current head still matches the expected sequence and hash.
- `read_events(workflow_id, after_seq=0, limit=...)`: bounded, ordered event pagination for audit/replay.
- `verify_chain(workflow_id)`: explicit full-chain integrity verification, not a prerequisite for every normal append.
- `transaction()`: explicit transaction context; no filesystem lock abstraction in the PostgreSQL implementation.

Within one database transaction, `append_event` must:

1. Check the unique idempotency key. If the existing event has the same event type and payload, return the existing event as an idempotent replay; if content differs, raise an idempotency conflict.
2. Lock the workflow head row (`SELECT ... FOR UPDATE`) or use an equivalent compare-and-swap update.
3. Require `current_seq = expected_seq` and `current_hash = expected_hash`; otherwise return a concurrency conflict and let the caller reload/re-evaluate.
4. Insert the event at `expected_seq + 1` with the existing canonical hash-chain fields.
5. Update the workflow snapshot/projection and head sequence/hash.
6. Update task projections and insert any required outbox record in the same transaction.
7. Commit all writes together. Any failure rolls back the event, projection, and outbox writes together.

A duplicate idempotency key is not silently accepted when the payload differs. A stale writer never overwrites a newer snapshot. The adapter must not weaken the existing domain-level schema validation or hash-chain verification.

## 5. Task claim, lease, and fencing contract

Task claims are a separate queue operation from workflow event append. They must be atomic and safe across multiple worker processes.

A claim transaction should:

1. Select one eligible task only when the parent workflow is in `EXECUTION`, its dependencies are complete, required approval is satisfied, the task state is claimable, and `available_at <= database_now()`. A task being individually `ready` is insufficient while its parent workflow is in `PLANNING`, `APPROVAL`, or another non-execution state.
2. Use `FOR UPDATE SKIP LOCKED` so concurrent workers do not claim the same task.
3. Create or renew the task lease with a unique worker identity, bounded expiry, and incremented fencing token.
4. Record an attempt/claim audit record and return the task plus the new fencing token.
5. Commit before the worker begins execution.

Every subsequent heartbeat, checkpoint, completion, or failure from a worker must include the fencing token. The write must atomically verify both that the supplied token equals the current lease fencing token and that the lease has not expired (`lease_expires_at > database_now()`). Reject writes for stale tokens and for expired leases, even when no replacement worker has claimed the task yet. Lease expiry permits another worker to claim; the old worker cannot commit after expiry or after a newer claim.

The database transaction must never execute user tools or long-running work while holding row locks. Claim quickly, commit, execute outside the transaction, then submit a short fenced state update.

A lease timeout is not proof that a non-idempotent external action did not happen. Do not automatically retry a non-idempotent task after an uncertain outcome; first reconcile evidence or require explicit approval, consistent with the current ledger rules.

## 6. Retry, cancellation, and dead-letter behavior

- Keep retries bounded by each task's `max_attempts`; preserve the existing default policy of at most three attempts only where a task is configured for that policy.
- Use persisted `available_at` for backoff scheduling; the proposed default schedule is 5s, 30s, and 120s plus jitter, configurable per task/workflow.
- Record attempt number, start/end timestamps, worker identity, outcome, error classification, and evidence references.
- Exhausted, invalid, or policy-blocked tasks move to `dead_letter_tasks`; they are not silently deleted.
- Cancellation is cooperative: workers observe a durable cancellation request at safe points, stop starting new side effects, checkpoint, and acknowledge cancellation.
- Never mark an interrupted or uncertain external action as failed-and-safe-to-retry without outcome reconciliation.

## 7. Event delivery and outbox

Any notification or downstream event that must follow a database state change is written to `outbox_events` in the same transaction as that state change. A separate dispatcher later publishes it and marks delivery. Delivery is at-least-once; consumers must deduplicate by stable event ID/idempotency key. No WhatsApp, n8n, or other external delivery is implemented by this contract.

## 8. Schema and migration policy

- Keep JSONL event/snapshot schema v1 readable. Do not silently alter existing v1 meanings.
- SQL migrations are ordered, immutable once applied, and tracked in a `schema_migrations` table with migration ID and checksum.
- Prefer additive migrations. Destructive/rewriting migrations require a separate reviewed migration plan and explicit authorization.
- Use `jsonb` for versioned event payloads/snapshots while promoting fields needed for uniqueness, ordering, claims, and indexes into typed columns.
- Store timestamps as `timestamptz`; use database time for lease comparisons.
- Use explicit foreign keys, unique constraints, check constraints, and indexes. Avoid relying on application-only checks for concurrency invariants.
- Database role should have only the permissions needed by the runtime adapter; credentials and role provisioning are outside this work package.

## 9. Initial index and constraint requirements

At minimum:

- `workflow_events(workflow_id, seq)` unique primary key.
- `workflow_events(workflow_id, idempotency_key)` unique.
- `workflow_tasks(state, available_at, priority)` claim candidate index, refined after query-plan testing.
- `task_leases(lease_expires_at)` for expired lease recovery.
- `task_attempts(workflow_id, task_id, attempt_number)` unique.
- `outbox_events(published_at, created_at)` for pending dispatch.

Use partial indexes for claimable/pending records where the predicate matches the actual claim query. Do not add speculative indexes without a corresponding query.

## 10. Compatibility and adapter conformance

Both adapters must satisfy the same domain invariants:

- same workflow transition validation and schema v1 event semantics;
- same idempotency behavior for same-key/same-payload and same-key/different-payload;
- monotonically increasing sequence and hash-chain continuity;
- no lost event or stale snapshot on concurrent append;
- replay and recovery produce the same domain snapshot;
- no double claim across concurrent workers; claims are impossible before the parent workflow reaches `EXECUTION`;
- stale fencing tokens and writes from expired leases are rejected;
- retries, cancellation, and dead-letter transitions are durable and auditable.

JSONL conformance tests run without PostgreSQL. PostgreSQL integration tests must run only against an explicitly provisioned disposable test database, use isolated schemas/database names, and clean up only their own fixtures. If no PostgreSQL service is available, those tests remain `NOT_RUN`, not PASS.

## 11. Implementation sequence

1. **This contract:** agree on table responsibilities, transactional append, lease/fencing semantics, compatibility, and failure behavior.
2. Add migration files and migration checksum validator; no database connection required for static validation.
3. Add a PostgreSQL adapter using an optional driver behind a separately selected dependency extra; do not make JSONL users install it.
4. Add adapter conformance tests with a disposable PostgreSQL service; keep service provisioning outside production.
5. Add atomic task-claim/heartbeat/checkpoint/complete/fail operations with fencing and concurrency tests.
6. Add worker service and API only after persistence and claim invariants pass.
7. Run trusted runtime and end-to-end acceptance before claiming deployed capability.

## 12. Explicit non-goals and status

This document does not create tables, connect to a database, add a driver dependency, provision credentials, start workers, schedule jobs, or enable external messaging. The PostgreSQL adapter, migrations, queue, distributed claims, worker lifecycle, and runtime acceptance remain **PROPOSED / NOT_IMPLEMENTED / NOT_RUN** until implementation and direct test evidence exist.

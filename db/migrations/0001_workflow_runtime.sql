-- Migration: 0001_workflow_runtime
-- Purpose: establish durable workflow projections, append-only events, leases,
-- attempts, dead letters, and transactional outbox. No runtime is enabled here.
-- PostgreSQL 14+.
--
-- The migration runner records this file's SHA-256 in schema_migrations in the
-- same transaction as the migration.

CREATE TABLE IF NOT EXISTS schema_migrations (
    migration_id text PRIMARY KEY CHECK (migration_id ~ '^[0-9]{4}
    workflow_id text PRIMARY KEY
        CHECK (workflow_id ~ '^[a-z0-9][a-z0-9-]{2,63}$'),
    state text NOT NULL,
    seq bigint NOT NULL CHECK (seq >= 1),
    head_hash char(64) NOT NULL CHECK (head_hash ~ '^[a-f0-9]{64}$'),
    snapshot jsonb NOT NULL CHECK (jsonb_typeof(snapshot) = 'object'),
    created_at timestamptz NOT NULL DEFAULT transaction_timestamp(),
    updated_at timestamptz NOT NULL DEFAULT transaction_timestamp()
);

CREATE TABLE workflow_events (
    workflow_id text NOT NULL REFERENCES workflows(workflow_id) ON DELETE RESTRICT,
    seq bigint NOT NULL CHECK (seq >= 1),
    event_id text NOT NULL UNIQUE CHECK (length(event_id) >= 8),
    occurred_at timestamptz NOT NULL,
    actor text NOT NULL CHECK (length(actor) >= 2),
    event_type text NOT NULL,
    idempotency_key text NOT NULL CHECK (length(idempotency_key) >= 8),
    previous_hash char(64) NOT NULL CHECK (previous_hash ~ '^[a-f0-9]{64}$'),
    event_hash char(64) NOT NULL CHECK (event_hash ~ '^[a-f0-9]{64}$'),
    payload jsonb NOT NULL CHECK (jsonb_typeof(payload) = 'object'),
    schema_version text NOT NULL CHECK (schema_version = '1.0.0'),
    PRIMARY KEY (workflow_id, seq),
    UNIQUE (workflow_id, idempotency_key)
);

CREATE TABLE workflow_tasks (
    workflow_id text NOT NULL REFERENCES workflows(workflow_id) ON DELETE RESTRICT,
    task_id text NOT NULL CHECK (length(task_id) BETWEEN 3 AND 64),
    state text NOT NULL CHECK (state IN ('pending', 'ready', 'active', 'completed', 'blocked', 'failed', 'cancelled')),
    priority integer NOT NULL DEFAULT 0,
    available_at timestamptz NOT NULL DEFAULT transaction_timestamp(),
    attempt integer NOT NULL DEFAULT 0 CHECK (attempt >= 0),
    max_attempts integer NOT NULL CHECK (max_attempts >= 1 AND attempt <= max_attempts),
    dependencies jsonb NOT NULL DEFAULT '[]'::jsonb CHECK (jsonb_typeof(dependencies) = 'array'),
    approval_required boolean NOT NULL DEFAULT false,
    approval_status text NOT NULL DEFAULT 'not-required'
        CHECK (approval_status IN ('not-required', 'pending', 'approved', 'denied')),
    idempotent boolean NOT NULL DEFAULT true,
    updated_at timestamptz NOT NULL DEFAULT transaction_timestamp(),
    PRIMARY KEY (workflow_id, task_id)
);

CREATE INDEX workflow_tasks_claim_candidates
    ON workflow_tasks (priority DESC, available_at, workflow_id, task_id)
    WHERE state = 'ready';

CREATE TABLE task_leases (
    workflow_id text NOT NULL,
    task_id text NOT NULL,
    worker_id text NOT NULL CHECK (length(worker_id) BETWEEN 1 AND 128),
    fencing_token bigint NOT NULL CHECK (fencing_token > 0),
    claimed_at timestamptz NOT NULL,
    lease_expires_at timestamptz NOT NULL,
    heartbeat_at timestamptz NOT NULL,
    PRIMARY KEY (workflow_id, task_id),
    FOREIGN KEY (workflow_id, task_id)
        REFERENCES workflow_tasks(workflow_id, task_id) ON DELETE RESTRICT,
    CHECK (lease_expires_at > claimed_at),
    CHECK (heartbeat_at >= claimed_at)
);

CREATE INDEX task_leases_expiry
    ON task_leases (lease_expires_at);

CREATE TABLE task_attempts (
    attempt_id uuid PRIMARY KEY,
    workflow_id text NOT NULL,
    task_id text NOT NULL,
    attempt_number integer NOT NULL CHECK (attempt_number >= 1),
    worker_id text NOT NULL CHECK (length(worker_id) BETWEEN 1 AND 128),
    fencing_token bigint NOT NULL CHECK (fencing_token > 0),
    started_at timestamptz NOT NULL,
    finished_at timestamptz,
    outcome text CHECK (outcome IN ('completed', 'failed', 'cancelled', 'uncertain')),
    error_class text,
    evidence_refs jsonb NOT NULL DEFAULT '[]'::jsonb CHECK (jsonb_typeof(evidence_refs) = 'array'),
    UNIQUE (workflow_id, task_id, attempt_number),
    FOREIGN KEY (workflow_id, task_id)
        REFERENCES workflow_tasks(workflow_id, task_id) ON DELETE RESTRICT,
    CHECK (finished_at IS NULL OR finished_at >= started_at),
    CHECK ((finished_at IS NULL AND outcome IS NULL) OR (finished_at IS NOT NULL AND outcome IS NOT NULL))
);

CREATE TABLE dead_letter_tasks (
    workflow_id text NOT NULL,
    task_id text NOT NULL,
    reason text NOT NULL CHECK (length(reason) >= 1),
    evidence_refs jsonb NOT NULL DEFAULT '[]'::jsonb CHECK (jsonb_typeof(evidence_refs) = 'array'),
    dead_lettered_at timestamptz NOT NULL DEFAULT transaction_timestamp(),
    PRIMARY KEY (workflow_id, task_id),
    FOREIGN KEY (workflow_id, task_id)
        REFERENCES workflow_tasks(workflow_id, task_id) ON DELETE RESTRICT
);

CREATE TABLE outbox_events (
    outbox_id uuid PRIMARY KEY,
    event_id text NOT NULL REFERENCES workflow_events(event_id) ON DELETE RESTRICT,
    dedupe_key text NOT NULL UNIQUE CHECK (length(dedupe_key) >= 8),
    event_type text NOT NULL,
    payload jsonb NOT NULL CHECK (jsonb_typeof(payload) = 'object'),
    created_at timestamptz NOT NULL DEFAULT transaction_timestamp(),
    published_at timestamptz,
    publish_attempts integer NOT NULL DEFAULT 0 CHECK (publish_attempts >= 0),
    last_error text,
    CHECK (published_at IS NULL OR published_at >= created_at)
);

CREATE INDEX outbox_events_pending
    ON outbox_events (created_at, outbox_id)
    WHERE published_at IS NULL;
),
    checksum char(64) NOT NULL CHECK (checksum ~ '^[a-f0-9]{64}
    workflow_id text PRIMARY KEY
        CHECK (workflow_id ~ '^[a-z0-9][a-z0-9-]{2,63}$'),
    state text NOT NULL,
    seq bigint NOT NULL CHECK (seq >= 1),
    head_hash char(64) NOT NULL CHECK (head_hash ~ '^[a-f0-9]{64}$'),
    snapshot jsonb NOT NULL CHECK (jsonb_typeof(snapshot) = 'object'),
    created_at timestamptz NOT NULL DEFAULT transaction_timestamp(),
    updated_at timestamptz NOT NULL DEFAULT transaction_timestamp()
);

CREATE TABLE workflow_events (
    workflow_id text NOT NULL REFERENCES workflows(workflow_id) ON DELETE RESTRICT,
    seq bigint NOT NULL CHECK (seq >= 1),
    event_id text NOT NULL UNIQUE CHECK (length(event_id) >= 8),
    occurred_at timestamptz NOT NULL,
    actor text NOT NULL CHECK (length(actor) >= 2),
    event_type text NOT NULL,
    idempotency_key text NOT NULL CHECK (length(idempotency_key) >= 8),
    previous_hash char(64) NOT NULL CHECK (previous_hash ~ '^[a-f0-9]{64}$'),
    event_hash char(64) NOT NULL CHECK (event_hash ~ '^[a-f0-9]{64}$'),
    payload jsonb NOT NULL CHECK (jsonb_typeof(payload) = 'object'),
    schema_version text NOT NULL CHECK (schema_version = '1.0.0'),
    PRIMARY KEY (workflow_id, seq),
    UNIQUE (workflow_id, idempotency_key)
);

CREATE TABLE workflow_tasks (
    workflow_id text NOT NULL REFERENCES workflows(workflow_id) ON DELETE RESTRICT,
    task_id text NOT NULL CHECK (length(task_id) BETWEEN 3 AND 64),
    state text NOT NULL CHECK (state IN ('pending', 'ready', 'active', 'completed', 'blocked', 'failed', 'cancelled')),
    priority integer NOT NULL DEFAULT 0,
    available_at timestamptz NOT NULL DEFAULT transaction_timestamp(),
    attempt integer NOT NULL DEFAULT 0 CHECK (attempt >= 0),
    max_attempts integer NOT NULL CHECK (max_attempts >= 1 AND attempt <= max_attempts),
    dependencies jsonb NOT NULL DEFAULT '[]'::jsonb CHECK (jsonb_typeof(dependencies) = 'array'),
    approval_required boolean NOT NULL DEFAULT false,
    approval_status text NOT NULL DEFAULT 'not-required'
        CHECK (approval_status IN ('not-required', 'pending', 'approved', 'denied')),
    idempotent boolean NOT NULL DEFAULT true,
    updated_at timestamptz NOT NULL DEFAULT transaction_timestamp(),
    PRIMARY KEY (workflow_id, task_id)
);

CREATE INDEX workflow_tasks_claim_candidates
    ON workflow_tasks (priority DESC, available_at, workflow_id, task_id)
    WHERE state = 'ready';

CREATE TABLE task_leases (
    workflow_id text NOT NULL,
    task_id text NOT NULL,
    worker_id text NOT NULL CHECK (length(worker_id) BETWEEN 1 AND 128),
    fencing_token bigint NOT NULL CHECK (fencing_token > 0),
    claimed_at timestamptz NOT NULL,
    lease_expires_at timestamptz NOT NULL,
    heartbeat_at timestamptz NOT NULL,
    PRIMARY KEY (workflow_id, task_id),
    FOREIGN KEY (workflow_id, task_id)
        REFERENCES workflow_tasks(workflow_id, task_id) ON DELETE RESTRICT,
    CHECK (lease_expires_at > claimed_at),
    CHECK (heartbeat_at >= claimed_at)
);

CREATE INDEX task_leases_expiry
    ON task_leases (lease_expires_at);

CREATE TABLE task_attempts (
    attempt_id uuid PRIMARY KEY,
    workflow_id text NOT NULL,
    task_id text NOT NULL,
    attempt_number integer NOT NULL CHECK (attempt_number >= 1),
    worker_id text NOT NULL CHECK (length(worker_id) BETWEEN 1 AND 128),
    fencing_token bigint NOT NULL CHECK (fencing_token > 0),
    started_at timestamptz NOT NULL,
    finished_at timestamptz,
    outcome text CHECK (outcome IN ('completed', 'failed', 'cancelled', 'uncertain')),
    error_class text,
    evidence_refs jsonb NOT NULL DEFAULT '[]'::jsonb CHECK (jsonb_typeof(evidence_refs) = 'array'),
    UNIQUE (workflow_id, task_id, attempt_number),
    FOREIGN KEY (workflow_id, task_id)
        REFERENCES workflow_tasks(workflow_id, task_id) ON DELETE RESTRICT,
    CHECK (finished_at IS NULL OR finished_at >= started_at),
    CHECK ((finished_at IS NULL AND outcome IS NULL) OR (finished_at IS NOT NULL AND outcome IS NOT NULL))
);

CREATE TABLE dead_letter_tasks (
    workflow_id text NOT NULL,
    task_id text NOT NULL,
    reason text NOT NULL CHECK (length(reason) >= 1),
    evidence_refs jsonb NOT NULL DEFAULT '[]'::jsonb CHECK (jsonb_typeof(evidence_refs) = 'array'),
    dead_lettered_at timestamptz NOT NULL DEFAULT transaction_timestamp(),
    PRIMARY KEY (workflow_id, task_id),
    FOREIGN KEY (workflow_id, task_id)
        REFERENCES workflow_tasks(workflow_id, task_id) ON DELETE RESTRICT
);

CREATE TABLE outbox_events (
    outbox_id uuid PRIMARY KEY,
    event_id text NOT NULL REFERENCES workflow_events(event_id) ON DELETE RESTRICT,
    dedupe_key text NOT NULL UNIQUE CHECK (length(dedupe_key) >= 8),
    event_type text NOT NULL,
    payload jsonb NOT NULL CHECK (jsonb_typeof(payload) = 'object'),
    created_at timestamptz NOT NULL DEFAULT transaction_timestamp(),
    published_at timestamptz,
    publish_attempts integer NOT NULL DEFAULT 0 CHECK (publish_attempts >= 0),
    last_error text,
    CHECK (published_at IS NULL OR published_at >= created_at)
);

CREATE INDEX outbox_events_pending
    ON outbox_events (created_at, outbox_id)
    WHERE published_at IS NULL;
),
    applied_at timestamptz NOT NULL DEFAULT transaction_timestamp()
);

CREATE TABLE workflows (
    workflow_id text PRIMARY KEY
        CHECK (workflow_id ~ '^[a-z0-9][a-z0-9-]{2,63}$'),
    state text NOT NULL,
    seq bigint NOT NULL CHECK (seq >= 1),
    head_hash char(64) NOT NULL CHECK (head_hash ~ '^[a-f0-9]{64}$'),
    snapshot jsonb NOT NULL CHECK (jsonb_typeof(snapshot) = 'object'),
    created_at timestamptz NOT NULL DEFAULT transaction_timestamp(),
    updated_at timestamptz NOT NULL DEFAULT transaction_timestamp()
);

CREATE TABLE workflow_events (
    workflow_id text NOT NULL REFERENCES workflows(workflow_id) ON DELETE RESTRICT,
    seq bigint NOT NULL CHECK (seq >= 1),
    event_id text NOT NULL UNIQUE CHECK (length(event_id) >= 8),
    occurred_at timestamptz NOT NULL,
    actor text NOT NULL CHECK (length(actor) >= 2),
    event_type text NOT NULL,
    idempotency_key text NOT NULL CHECK (length(idempotency_key) >= 8),
    previous_hash char(64) NOT NULL CHECK (previous_hash ~ '^[a-f0-9]{64}$'),
    event_hash char(64) NOT NULL CHECK (event_hash ~ '^[a-f0-9]{64}$'),
    payload jsonb NOT NULL CHECK (jsonb_typeof(payload) = 'object'),
    schema_version text NOT NULL CHECK (schema_version = '1.0.0'),
    PRIMARY KEY (workflow_id, seq),
    UNIQUE (workflow_id, idempotency_key)
);

CREATE TABLE workflow_tasks (
    workflow_id text NOT NULL REFERENCES workflows(workflow_id) ON DELETE RESTRICT,
    task_id text NOT NULL CHECK (length(task_id) BETWEEN 3 AND 64),
    state text NOT NULL CHECK (state IN ('pending', 'ready', 'active', 'completed', 'blocked', 'failed', 'cancelled')),
    priority integer NOT NULL DEFAULT 0,
    available_at timestamptz NOT NULL DEFAULT transaction_timestamp(),
    attempt integer NOT NULL DEFAULT 0 CHECK (attempt >= 0),
    max_attempts integer NOT NULL CHECK (max_attempts >= 1 AND attempt <= max_attempts),
    dependencies jsonb NOT NULL DEFAULT '[]'::jsonb CHECK (jsonb_typeof(dependencies) = 'array'),
    approval_required boolean NOT NULL DEFAULT false,
    approval_status text NOT NULL DEFAULT 'not-required'
        CHECK (approval_status IN ('not-required', 'pending', 'approved', 'denied')),
    idempotent boolean NOT NULL DEFAULT true,
    updated_at timestamptz NOT NULL DEFAULT transaction_timestamp(),
    PRIMARY KEY (workflow_id, task_id)
);

CREATE INDEX workflow_tasks_claim_candidates
    ON workflow_tasks (priority DESC, available_at, workflow_id, task_id)
    WHERE state = 'ready';

CREATE TABLE task_leases (
    workflow_id text NOT NULL,
    task_id text NOT NULL,
    worker_id text NOT NULL CHECK (length(worker_id) BETWEEN 1 AND 128),
    fencing_token bigint NOT NULL CHECK (fencing_token > 0),
    claimed_at timestamptz NOT NULL,
    lease_expires_at timestamptz NOT NULL,
    heartbeat_at timestamptz NOT NULL,
    PRIMARY KEY (workflow_id, task_id),
    FOREIGN KEY (workflow_id, task_id)
        REFERENCES workflow_tasks(workflow_id, task_id) ON DELETE RESTRICT,
    CHECK (lease_expires_at > claimed_at),
    CHECK (heartbeat_at >= claimed_at)
);

CREATE INDEX task_leases_expiry
    ON task_leases (lease_expires_at);

CREATE TABLE task_attempts (
    attempt_id uuid PRIMARY KEY,
    workflow_id text NOT NULL,
    task_id text NOT NULL,
    attempt_number integer NOT NULL CHECK (attempt_number >= 1),
    worker_id text NOT NULL CHECK (length(worker_id) BETWEEN 1 AND 128),
    fencing_token bigint NOT NULL CHECK (fencing_token > 0),
    started_at timestamptz NOT NULL,
    finished_at timestamptz,
    outcome text CHECK (outcome IN ('completed', 'failed', 'cancelled', 'uncertain')),
    error_class text,
    evidence_refs jsonb NOT NULL DEFAULT '[]'::jsonb CHECK (jsonb_typeof(evidence_refs) = 'array'),
    UNIQUE (workflow_id, task_id, attempt_number),
    FOREIGN KEY (workflow_id, task_id)
        REFERENCES workflow_tasks(workflow_id, task_id) ON DELETE RESTRICT,
    CHECK (finished_at IS NULL OR finished_at >= started_at),
    CHECK ((finished_at IS NULL AND outcome IS NULL) OR (finished_at IS NOT NULL AND outcome IS NOT NULL))
);

CREATE TABLE dead_letter_tasks (
    workflow_id text NOT NULL,
    task_id text NOT NULL,
    reason text NOT NULL CHECK (length(reason) >= 1),
    evidence_refs jsonb NOT NULL DEFAULT '[]'::jsonb CHECK (jsonb_typeof(evidence_refs) = 'array'),
    dead_lettered_at timestamptz NOT NULL DEFAULT transaction_timestamp(),
    PRIMARY KEY (workflow_id, task_id),
    FOREIGN KEY (workflow_id, task_id)
        REFERENCES workflow_tasks(workflow_id, task_id) ON DELETE RESTRICT
);

CREATE TABLE outbox_events (
    outbox_id uuid PRIMARY KEY,
    event_id text NOT NULL REFERENCES workflow_events(event_id) ON DELETE RESTRICT,
    dedupe_key text NOT NULL UNIQUE CHECK (length(dedupe_key) >= 8),
    event_type text NOT NULL,
    payload jsonb NOT NULL CHECK (jsonb_typeof(payload) = 'object'),
    created_at timestamptz NOT NULL DEFAULT transaction_timestamp(),
    published_at timestamptz,
    publish_attempts integer NOT NULL DEFAULT 0 CHECK (publish_attempts >= 0),
    last_error text,
    CHECK (published_at IS NULL OR published_at >= created_at)
);

CREATE INDEX outbox_events_pending
    ON outbox_events (created_at, outbox_id)
    WHERE published_at IS NULL;

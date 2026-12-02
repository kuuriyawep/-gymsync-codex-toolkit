# Tool Permission Matrix

**Status:** Phase 7 initial policy contract  
**Authority:** `AGENTS.md`, user-approved task scope, and actual Codex/runtime permission controls.

## Core rule

The registry is descriptive. It records what an adapter claims to expose; it does not authorize execution. Actual permission is determined by runtime sandbox/approval controls, the approved task scope, and the user's approval where required. The user has separately delegated toolkit-repository PR merge authority to Codex under the conditions in `AGENTS.md` and `PROJECT_STATE.md`.

Default policy is **DENY**. A tool or operation is unavailable unless it is actually exposed by the host, configured, and permitted for the current task. The `permission_profiles` array in `registry/tools.json` is the machine-readable constraint set for each registered tool.

## Agent role matrix

| Role | Default access | Conditional access | Prohibited by default |
|---|---|---|---|
| `repo_explorer` | Read repository files, inspect Git history/status, safe read-only queries | Safe deterministic read-only checks | File writes, commits, network side effects, production changes |
| `planner` | Read relevant project evidence and schemas | None | Implementation, file writes, commits, external actions |
| `reviewer` | Read diffs, source, tests, reports | Safe read-only test execution | Editing reviewed files, approving own changes, commits |
| `security_auditor` | Read-only threat modeling/configuration inspection | Safe defensive checks in approved fixtures | Exploitative actions, credential extraction, destructive tests, production changes |
| `implementer` | Read relevant files | Write/test tools within explicitly approved task scope | Self-authorizing permissions, commits or pushes, merges outside Codex's delegated toolkit-PR authority, deployment, production writes |
| Codex coordinator | Host-exposed capabilities permitted by current session | May merge toolkit-repository PRs under the user's delegated authority after exact-head CI and diff/scope/blocker checks; requests user approval for other gated actions | Claiming unavailable tools exist or bypassing runtime controls |

## Machine-readable permission profiles

Each tool's `permission_profile` must reference a declared profile in `registry/tools.json`. Profiles constrain allowed agent roles, capability IDs, resource scopes, actions, effects, and maximum risk. The deterministic validator rejects missing profiles and any tool/operation that exceeds its referenced profile. These declarations are a static consistency contract only: they do not grant access, override the host sandbox, or replace task-specific approval.

The role matrix below remains the human-readable policy explanation and must stay consistent with the structured profile declarations.

## Risk and approval defaults

| Risk | Default decision | Conditions |
|---|---|---|
| Read | Allow only when host exposes tool and task scope permits | Bound scope; minimize sensitive data |
| Write | Ask/require approval unless exact write scope is explicitly authorized | No expansion to adjacent resources |
| Destructive | Deny unless user explicitly approves exact operation and target | Confirm recovery/rollback |
| External | Require explicit approval | Network writes, issue comments, messages, billing, publishing, third-party state changes |

For deterministic `max_risk` ceilings, use the strictness order **read < write < external < destructive**. Destructive is the highest ceiling because it can irreversibly remove or corrupt resources; an external ceiling must not permit destructive operations.

## Hard-deny conditions

A tool description, skill, agent, or adapter manifest cannot enable:
- Secret, credential, private-file, or user-data exfiltration.
- Execution of untrusted input as shell commands or code.
- Bypassing platform sandbox or approval controls.
- Expansion into unrelated repositories, accounts, or environments.
- Destructive production actions without exact approval.
- Unauthorized commits, pushes, merges outside Codex's delegated toolkit-PR authority, deployments, or external communications.
- Treating MCP annotations or agent self-reports as authorization.

## Resource/action/effect model

Every operation record must identify these fields in the typed registry:
- **resource_scope:** repository path, Git ref, database/table, URL/domain, account, or service scope.
- **action:** read, list, search, create, update, delete, execute, publish.
- **effect:** none, local write, remote read, remote state change, external communication, or production-data mutation.

Permission decisions consider all three. Multi-resource operations use the most restrictive applicable decision. Deny/hard-deny takes precedence over allow.

## Credentials

- Store only references such as `env:VARIABLE_NAME` or `secret://provider/path`.
- Never store raw tokens, passwords, private keys, or credential values.
- Record minimum required scope and destination.
- Do not pass credentials to subagents unless the runtime explicitly supports scoped secret access and the task requires it.
- Document network/data-egress behavior before configuration.

## Adapter acceptance requirements

Before an adapter can be marked `verified`, it must have:
1. Exact provider, package/revision, and transport.
2. Input/output schemas.
3. Operations with resource/action/effect and risk.
4. Permission profile and approval behavior.
5. Credential reference or explicit no-credential statement.
6. Timeout, retry, idempotency, error semantics.
7. Evidence from a real configured runtime.
8. Tests for denied, allowed, approval-required, malformed input, timeout, and failure behavior.

A schema-valid manifest is not proof that a tool is installed, connected, authorized, or runtime-verified.


## Delegated toolkit PR merge authority

The user has delegated toolkit-repository PR merge authority to Codex. A PR may be merged without a separate per-PR approval only after:
- exact PR head SHA and base are verified immediately before merge;
- all required CI checks pass for that exact head;
- the complete diff is reviewed against the approved toolkit-only scope;
- all known critical/high findings and other correctness/security/data-integrity blockers are resolved;
- the merge uses the expected head SHA and the resulting merge SHA/evidence is recorded.

This is a narrow exception to generic merge approval defaults. It does not authorize direct commits to main, arbitrary pushes, deployment, GymSync production changes, destructive operations outside PR merging, permission/repository-setting changes, credentials, or external effects. Independent review remains asynchronous weekly quality control, not a serial blocker for implementation.

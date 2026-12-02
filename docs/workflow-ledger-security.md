# Workflow Ledger Filesystem Boundary

The local workflow ledger is an append-only event store with a rebuildable snapshot. Its private store is expected to remain outside Git worktrees. Filesystem containment is part of the ledger's safety contract.

## Required boundary

- The workflow store is resolved to its canonical path and must remain outside Git working trees.
- A workflow-ID directory must be a real directory directly beneath the configured store; it must not be a symbolic link.
- `events.jsonl`, `snapshot.json`, and the writer lock must not be symbolic links.
- Existing event and snapshot files must be regular files directly beneath the workflow directory.
- Reads use no-follow opens where supported and verify the opened file descriptor is regular.
- Event appends use no-follow opens and restrictive file permissions.
- Snapshot writes remain atomic and are performed only inside the verified workflow directory.
- Any symlink or path escape is a hard error. The ledger must fail closed without reading, overwriting, truncating, or deleting the external target.

## Recovery behavior

A rejected symlink is a storage-boundary error, not a corrupt event chain. Preserve the link and target for investigation; do not automatically unlink, repair, or replace them. Recovery may proceed only after the user/operator has restored a valid regular-file layout and the event chain verifies.

These checks are local filesystem defenses. They do not prove safety against a fully privileged or same-user adversary able to mutate parent directories concurrently; the private-store permission requirement remains mandatory.

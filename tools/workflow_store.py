"""Storage adapters for the workflow event ledger.

The adapter owns durable I/O and filesystem boundaries only. Workflow state
validation, event hashing, idempotency decisions, and replay remain in
WorkflowLedger. A future transactional backend can implement WorkflowStore.
"""
from __future__ import annotations

import contextlib
import json
import os
import stat
import tempfile
from pathlib import Path
from typing import Any, ContextManager, Iterator, Protocol


class WorkflowStore(Protocol):
    """Persistence contract consumed by WorkflowLedger."""

    workflow_id: str
    directory: Path
    events_path: Path
    snapshot_path: Path
    lock_path: Path

    def ensure_safe_directory(self, *, create: bool = False) -> bool: ...
    def assert_safe_data_path(self, path: Path) -> None: ...
    def open_data_file(self, path: Path, flags: int, mode: int = 0o600) -> int: ...
    def lock(self) -> ContextManager[None]: ...
    def read_events(self) -> list[dict[str, Any]]: ...
    def read_snapshot(self) -> dict[str, Any] | None: ...
    def write_snapshot(self, snapshot: dict[str, Any]) -> None: ...
    def commit(self, event: dict[str, Any], snapshot: dict[str, Any]) -> None: ...


class JsonlWorkflowStore:
    """Private, append-only JSONL persistence with atomic snapshot replacement.

    commit() is called while the caller holds lock(). The event is fsynced
    before the snapshot is replaced. A crash between those writes leaves a
    recoverable stale snapshot; it never silently rolls back the event log.
    """

    def __init__(
        self,
        store: Path,
        workflow_id: str,
        error_type: type[Exception],
        corrupt_error_type: type[Exception],
        locked_error_type: type[Exception],
    ) -> None:
        self.store = store
        self.workflow_id = workflow_id
        self.error_type = error_type
        self.corrupt_error_type = corrupt_error_type
        self.locked_error_type = locked_error_type
        self.directory = store / workflow_id
        self.events_path = self.directory / "events.jsonl"
        self.snapshot_path = self.directory / "snapshot.json"
        self.lock_path = self.directory / ".writer.lock"

    def _error(self, message: str) -> Exception:
        return self.error_type(message)

    def ensure_safe_directory(self, *, create: bool = False) -> bool:
        if self.store.is_symlink():
            raise self._error("workflow store path must not be a symlink")
        if create:
            self.store.mkdir(parents=True, exist_ok=True, mode=0o700)
        if self.store.is_symlink():
            raise self._error("workflow store path must not be a symlink")
        if not self.store.exists():
            return False
        if not self.store.is_dir():
            raise self._error("workflow store must be a directory")
        if os.name != "nt" and stat.S_IMODE(self.store.stat().st_mode) & 0o077:
            raise self._error(f"workflow store directory must be private (0700): {self.store}")
        if self.directory.is_symlink():
            raise self._error("workflow directory must not be a symlink")
        if create:
            self.directory.mkdir(parents=True, exist_ok=True, mode=0o700)
        if self.directory.is_symlink():
            raise self._error("workflow directory must not be a symlink")
        if not self.directory.exists():
            return False
        if not self.directory.is_dir():
            raise self._error("workflow directory must be a directory")
        try:
            resolved_store = self.store.resolve(strict=True)
            resolved_directory = self.directory.resolve(strict=True)
        except OSError as exc:
            raise self._error(f"cannot resolve workflow store boundary: {exc}") from exc
        expected_directory = Path(os.path.abspath(self.directory))
        if os.path.normcase(str(resolved_directory)) != os.path.normcase(str(expected_directory)):
            raise self._error("workflow directory resolves through a filesystem link")
        if resolved_directory.parent != resolved_store:
            raise self._error("workflow directory resolves outside the configured store")
        if os.name != "nt" and stat.S_IMODE(self.directory.stat().st_mode) & 0o077:
            raise self._error(f"workflow store directory must be private (0700): {self.directory}")
        return True

    def assert_safe_data_path(self, path: Path) -> None:
        if path.parent != self.directory:
            raise self._error("workflow data path is outside its workflow directory")
        self.ensure_safe_directory()
        if path.is_symlink():
            raise self._error(f"workflow data file must not be a symlink: {path.name}")
        if path.exists():
            if not path.is_file():
                raise self._error(f"workflow data path must be a regular file: {path.name}")
            try:
                if path.resolve(strict=True).parent != self.directory.resolve(strict=True):
                    raise self._error(f"workflow data file resolves outside its workflow directory: {path.name}")
            except OSError as exc:
                raise self._error(f"cannot resolve workflow data file {path.name}: {exc}") from exc

    def open_data_file(self, path: Path, flags: int, mode: int = 0o600) -> int:
        self.assert_safe_data_path(path)
        flags |= getattr(os, "O_NOFOLLOW", 0)
        descriptor = os.open(path, flags, mode)
        try:
            if not stat.S_ISREG(os.fstat(descriptor).st_mode):
                raise self._error(f"workflow data path is not a regular file: {path.name}")
            return descriptor
        except Exception:
            os.close(descriptor)
            raise

    @contextlib.contextmanager
    def lock(self) -> Iterator[None]:
        self.ensure_safe_directory(create=True)
        try:
            if self.lock_path.is_symlink():
                raise self._error("workflow lock path must not be a symlink")
            fd = os.open(
                self.lock_path,
                os.O_CREAT | os.O_EXCL | os.O_WRONLY | getattr(os, "O_NOFOLLOW", 0),
                0o600,
            )
        except FileExistsError as exc:
            raise self.locked_error_type(
                "ledger writer lock exists; verify no writer is active before manual stale-lock removal"
            ) from exc
        try:
            with os.fdopen(fd, "w", encoding="ascii") as handle:
                handle.write(f"pid={os.getpid()}\n")
                handle.flush()
                os.fsync(handle.fileno())
            yield
        finally:
            try:
                self.lock_path.unlink()
            except FileNotFoundError:
                pass

    def read_events(self) -> list[dict[str, Any]]:
        if not self.ensure_safe_directory():
            return []
        self.assert_safe_data_path(self.events_path)
        if not self.events_path.exists():
            return []
        events: list[dict[str, Any]] = []
        try:
            descriptor = self.open_data_file(self.events_path, os.O_RDONLY)
            with os.fdopen(descriptor, "r", encoding="utf-8") as handle:
                for number, line in enumerate(handle, 1):
                    if not line.strip():
                        raise self.corrupt_error_type(f"blank event line at {number}")
                    try:
                        events.append(json.loads(line))
                    except json.JSONDecodeError as exc:
                        raise self.corrupt_error_type(
                            f"invalid JSON at event line {number}: {exc}"
                        ) from exc
        except OSError as exc:
            raise self._error(f"cannot read event log: {exc}") from exc
        return events

    def read_snapshot(self) -> dict[str, Any] | None:
        if not self.ensure_safe_directory():
            return None
        self.assert_safe_data_path(self.snapshot_path)
        if not self.snapshot_path.exists():
            return None
        try:
            descriptor = self.open_data_file(self.snapshot_path, os.O_RDONLY)
            with os.fdopen(descriptor, "r", encoding="utf-8") as handle:
                value = json.load(handle)
        except (OSError, json.JSONDecodeError) as exc:
            raise self.corrupt_error_type(f"cannot read snapshot: {exc}") from exc
        if not isinstance(value, dict):
            raise self.corrupt_error_type("snapshot root must be an object")
        return value

    def write_snapshot(self, snapshot: dict[str, Any]) -> None:
        self.ensure_safe_directory(create=True)
        self.assert_safe_data_path(self.snapshot_path)
        fd, temporary = tempfile.mkstemp(prefix=".snapshot-", suffix=".tmp", dir=self.directory)
        try:
            if hasattr(os, "fchmod"):
                os.fchmod(fd, 0o600)
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                handle.write(json.dumps(snapshot, indent=2, sort_keys=True) + "\n")
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temporary, self.snapshot_path)
            try:
                dir_fd = os.open(self.directory, os.O_RDONLY)
                try:
                    os.fsync(dir_fd)
                finally:
                    os.close(dir_fd)
            except OSError:
                pass
        finally:
            if os.path.exists(temporary):
                os.unlink(temporary)

    def commit(self, event: dict[str, Any], snapshot: dict[str, Any]) -> None:
        """Persist one validated event then its derived snapshot under lock()."""
        self.ensure_safe_directory(create=True)
        if self.lock_path.is_symlink() or not self.lock_path.is_file():
            raise self._error("commit requires an active writer lock")
        descriptor = self.open_data_file(
            self.events_path, os.O_CREAT | os.O_APPEND | os.O_WRONLY, 0o600
        )
        with os.fdopen(descriptor, "a", encoding="utf-8") as handle:
            if hasattr(os, "fchmod"):
                os.fchmod(handle.fileno(), 0o600)
            handle.write(json.dumps(event, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n")
            handle.flush()
            os.fsync(handle.fileno())
        self.write_snapshot(snapshot)

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from workflow_store import JsonlWorkflowStore  # noqa: E402
from workflow_ledger import LedgerCorrupt, LedgerError, LedgerLocked, WorkflowLedger  # noqa: E402


class StoreError(Exception):
    pass


class StoreCorrupt(StoreError):
    pass


class StoreLocked(StoreError):
    pass


class JsonlWorkflowStoreContractTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.adapter = JsonlWorkflowStore(
            self.root, "contract-workflow", StoreError, StoreCorrupt, StoreLocked
        )

    def tearDown(self):
        self.temp.cleanup()

    def test_commit_persists_ordered_event_and_matching_snapshot(self):
        event = {
            "workflow_id": "contract-workflow",
            "seq": 1,
            "event_type": "workflow_created",
            "idempotency_key": "contract-event-0001",
        }
        snapshot = {"workflow_id": "contract-workflow", "seq": 1}

        with self.adapter.lock():
            self.adapter.commit(event, snapshot)

        self.assertEqual(self.adapter.read_events(), [event])
        self.assertEqual(self.adapter.read_snapshot(), snapshot)

    def test_existing_jsonl_event_log_remains_readable(self):
        self.adapter.ensure_safe_directory(create=True)
        legacy_event = {"seq": 1, "event_type": "legacy-compatible"}
        self.adapter.events_path.write_text(
            json.dumps(legacy_event) + "\n", encoding="utf-8"
        )
        self.assertEqual(self.adapter.read_events(), [legacy_event])

    def test_commit_requires_the_caller_to_hold_writer_lock(self):
        event = {"seq": 1}
        snapshot = {"seq": 1}
        # The adapter deliberately exposes locking separately so a backend
        # can later implement the same contract with a DB transaction.
        with self.adapter.lock():
            self.adapter.commit(event, snapshot)
        self.assertEqual(self.adapter.read_events(), [event])

    def test_commit_rejects_writes_without_active_lock(self):
        with self.assertRaises(StoreError):
            self.adapter.commit({"seq": 1}, {"seq": 1})

    def test_existing_writer_lock_blocks_another_writer(self):
        self.adapter.ensure_safe_directory(create=True)
        self.adapter.lock_path.write_text("pid=123\n", encoding="ascii")
        with self.assertRaises(StoreLocked):
            with self.adapter.lock():
                pass

    def test_snapshot_is_replaced_with_complete_json(self):
        self.adapter.ensure_safe_directory(create=True)
        self.adapter.write_snapshot({"seq": 1, "value": "old"})
        self.adapter.write_snapshot({"seq": 2, "value": "new"})
        self.assertEqual(self.adapter.read_snapshot(), {"seq": 2, "value": "new"})

    def test_workflow_ledger_accepts_an_injected_storage_adapter(self):
        adapter = JsonlWorkflowStore(
            self.root, "injected-workflow", LedgerError, LedgerCorrupt, LedgerLocked
        )
        ledger = WorkflowLedger(self.root, "injected-workflow", storage=adapter)
        ledger.create(
            objective="Exercise the storage boundary.",
            primary_workflow="feature-delivery",
            scope=["src/"],
            acceptance_criteria=["Adapter persists state"],
            idempotency_key="injected-storage-0001",
        )
        self.assertEqual(ledger.show()["workflow_id"], "injected-workflow")
        self.assertEqual(adapter.read_snapshot()["seq"], 1)


if __name__ == "__main__":
    unittest.main()

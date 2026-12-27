"""Synthetic Codex rollouts only. Run with python3 -B .codex/test_review_reminder.py."""
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from review_reminder import reminder


def event(kind, **fields):
    return {"type": "event_msg", "payload": {"type": kind, "turn_id": "t", **fields}}


def edit(name="app.py", **extra):
    return event("patch_apply_end", changes={name: {}}, success=True, **extra)


def spawn(role):
    return {"type": "response_item", "payload": {"type": "function_call", "name": "spawn_agent",
            "arguments": json.dumps({"agent_type": role})}}


class Reminder(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "fake.jsonl"
        self.data = dict(turn_id="t", transcript_path=str(self.path), hook_event_name="Stop",
                         stop_hook_active=False)
        env = patch.dict(os.environ, {"HQ_HANDOFF": ""})
        env.start()
        self.addCleanup(env.stop)

    def check(self, *rows, **fields):
        self.path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
        return reminder({**self.data, **fields})

    def test_one_generic_nudge(self):
        reason = self.check(edit("personal-detail.ts"))
        self.assertTrue(reason)
        self.assertNotIn("personal-detail", reason)
        self.assertIsNone(self.check(edit(), stop_hook_active=True))
        self.assertIsNone(self.check(edit(), hook_event_name="SubagentStop"))
        os.environ["HQ_HANDOFF"] = "1"
        self.assertIsNone(self.check(edit()))

    def test_only_successful_code_patch_this_turn(self):
        self.assertIsNone(self.check(edit("note.md"), edit(turn_id="other"),
                                     event("patch_apply_end", changes={"x.py": {}}, success=False)))
        self.assertIsNone(self.check(edit(), event("task_started", turn_id="new")))
        self.assertIsNone(self.check({"type": "response_item", "payload": {"text": "edit app.py"}}))

    def test_review_after_last_edit(self):
        self.assertTrue(self.check(edit(), spawn("builder")))
        self.assertIsNone(self.check(edit(), spawn("reviewer")))
        self.assertTrue(self.check(edit(), spawn("reviewer"), edit("x.js")))

    def test_completed_items(self):
        file = event("item_completed", item=dict(type="FileChange", status="completed", changes={"app.swift": {}}))
        agent = event("item_completed", item=dict(type="CollabAgentToolCall", tool="spawn_agent", status="completed"))
        self.assertTrue(self.check(file))
        self.assertIsNone(self.check(file, agent))

    def test_no_transcript_or_corrupt_data(self):
        self.assertIsNone(reminder(self.data))
        self.assertIsNone(reminder(None))
        self.assertIsNone(self.check(edit(), turn_id=None))
        self.assertIsNone(self.check(edit(), transcript_path=None))
        self.assertIsNone(self.check(edit(), []))
        self.path.write_bytes(b"{broken")
        self.assertIsNone(reminder(self.data))


if __name__ == "__main__":
    unittest.main()

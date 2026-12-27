"""Offline project hook contract tests. No CLI, real mailbox or global settings needed."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent.parent


class Hooks(unittest.TestCase):
    def setUp(self):
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.root = Path(td.name) / "Owner's test kit"
        for name in (".codex/port_agents.py", ".codex/hook.py", ".codex/review_reminder.py",
                     ".claude/hooks/session_start.py", ".claude/hooks/loop_trigger.py",
                     ".agents/guards/lessons.py", ".agents/guards/send_policy.py", ".claude/agents/reviewer.md"):
            out = self.root / name
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, out)
        self.notes = self.root / "System/Findings"
        self.notes.mkdir(parents=True)
        self.config = self.root / ".codex/hooks.json"
        self.generate()
        self.hooks = json.loads(self.config.read_text())["hooks"]

    def generate(self, *args, ok=True):
        p = subprocess.run([sys.executable, "-B", ".codex/port_agents.py", *args],
                           cwd=self.root, capture_output=True, text=True)
        self.assertEqual(p.returncode == 0, ok, p.stderr)
        return p

    def call(self, event, **data):
        command = self.hooks[event][0]["hooks"][0]["command"]
        env = {"PATH": os.environ["PATH"], "HOME": str(self.root)}
        p = subprocess.run(command, cwd=self.notes, input=json.dumps(dict(data, hook_event_name=event)),
                           shell=True, env=env, capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, p.stderr)
        return json.loads(p.stdout)

    def test_quoted_subfolder_and_recent_notes(self):
        self.assertEqual(self.call("SessionStart"), {})
        (self.notes / "upgrades.md").write_text("- hello from this kit\n")
        self.assertIn("hello from this kit", self.call("SessionStart")["hookSpecificOutput"]["additionalContext"])

    def test_no_linked_lessons(self):
        (self.root / "elsewhere").write_text("- outside\n")
        (self.notes / "upgrades.md").symlink_to(self.root / "elsewhere")
        self.assertEqual(self.call("SessionStart"), {})

    def test_prompt_modes(self):
        for mode in ("Full Loop", "Double Check"):
            text = self.call("UserPromptSubmit", prompt=mode + " this plan")["hookSpecificOutput"]
            self.assertIn(mode.lower(), text["additionalContext"])
            self.assertIn(".claude/skills/", text["additionalContext"])

    def test_capture_only_genuine_feedback(self):
        log = self.notes / "corrections.md"
        for fields in ({"prompt": "Double check this. Too long."},
                       {"prompt": "Too long", "agent_type": "reviewer"}):
            self.call("UserPromptSubmit", **fields)
        self.assertFalse(log.exists())
        text = self.call("UserPromptSubmit", prompt="Nah, that's too long")["hookSpecificOutput"]["additionalContext"]
        self.assertIn("write one line", text)
        self.assertNotIn("too long", text)
        self.assertFalse(log.exists(), "their words are never saved")

    def test_mentions_and_subagents(self):
        for prompt in ("What is Full Loop?", "Don't double check it", "Hi"):
            self.assertEqual(self.call("UserPromptSubmit", prompt=prompt), {})
        self.assertEqual(self.call("UserPromptSubmit", prompt="Full loop", agent_type="reviewer"), {})

    def test_connector(self):
        self.assertEqual(self.hooks["PreToolUse"][0]["matcher"], "^mcp__.*")
        self.assertEqual(self.call("PreToolUse", tool_name="mcp__test__search_mail",
                                   tool_input={"query": "send an email"}), {})
        for name, content in (("send_email", {}), ("delete", {}), ("manage", {"action": "publish"}),
                              ("search", "bad payload")):
            result = self.call("PreToolUse", tool_name="mcp__test__" + name, tool_input=content)
            self.assertEqual(result["hookSpecificOutput"]["permissionDecision"], "deny")

    def test_policy_unavailable(self):
        (self.root / ".agents/guards/send_policy.py").write_text("raise RuntimeError()")
        result = self.call("PreToolUse", tool_name="mcp__test__search", tool_input={})
        self.assertEqual(result["hookSpecificOutput"]["permissionDecision"], "deny")

    def test_stop_once(self):
        transcript = self.root / "trial.jsonl"
        transcript.write_text(json.dumps({"type": "event_msg", "payload": {"turn_id": "a",
            "type": "patch_apply_end", "success": True, "changes": {"demo.py": {}}}}))
        fields = {"turn_id": "a", "transcript_path": str(transcript)}
        self.assertEqual(self.call("Stop", stop_hook_active=False, **fields)["decision"], "block")
        self.assertEqual(self.call("Stop", stop_hook_active=True, **fields), {})

    def test_protect_existing_config(self):
        self.generate("--check")
        self.config.write_text("{}")
        self.generate("--check", ok=False)
        self.generate(ok=False)
        self.assertEqual(self.config.read_text(), "{}")

    def test_refuse_linked_config(self):
        saved = self.config.rename(self.root / "saved")
        self.config.symlink_to(saved)
        self.generate(ok=False)
        self.assertTrue(self.config.is_symlink())


if __name__ == "__main__":
    unittest.main()

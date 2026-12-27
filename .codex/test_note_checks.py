"""In-memory patches and disposable notes. No Codex sign-in needed."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from note_checks import check_patch

KIT = Path(__file__).resolve().parents[1]


class Notes(unittest.TestCase):
    def setUp(self):
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.root = Path(td.name).resolve()
        (self.root / "Notes").mkdir()
        (self.root / "Notes/Old.md").write_text("# Old\n")

    def check(self, body, cwd=None):
        cmd = "*** Begin Patch\n" + body + "\n*** End Patch"
        return check_patch(self.root, {"cwd": str(cwd or self.root), "tool_input": {"command": cmd}})

    def test_style(self):
        for suffix in (".md", ".mdc"):
            self.assertIn("long dash", self.check("*** Add File: New" + suffix + "\n+bad \u2014"))
        self.assertIsNone(self.check("*** Update File: Notes/Old.md\n@@\n-\u2014\n [[Missing]]\n+ok"))

    def test_references_and_aliases(self):
        self.assertIsNone(self.check("*** Add File: New.md\n+[[Old#Details|label]] [[#Intro]] [[Notes/Old.md]]"))
        self.assertIn("wikilink", self.check("*** Update File: New.md\n@@\n+[[Missing]]"))
        self.assertIsNone(self.check("*** Add File: New.md\n+[[Missing]] was removed"))

    def test_local_paths(self):
        self.assertIn("path", self.check("*** Add File: New.md\n+See `file.py`"))
        self.assertIsNone(self.check("*** Add File: New.md\n+See `Notes/Old.md`"))
        self.assertIsNone(self.check("*** Add File: New.md\n+See `file.py`\n*** Add File: file.py\n+ok"))

    def test_sibling_notes_and_subdirectories(self):
        body = "*** Add File: A.md\n+[[B]] and `Notes/B.md`\n*** Add File: B.md\n+[[A]]"
        self.assertIsNone(self.check(body, self.root / "Notes"))
        self.assertFalse((self.root / "Notes/A.md").exists())

    def test_rename_and_delete(self):
        body = "*** Update File: Notes/Old.md\n*** Move to: New.md\n@@\n+[[New]]"
        self.assertIsNone(self.check(body))
        self.assertIn("wikilink", self.check(body + "\n+[[Old]]"))
        self.assertIn("path", self.check("*** Delete File: Notes/Old.md\n*** Add File: New.md\n+`Notes/Old.md`"))
        self.assertEqual((self.root / "Notes/Old.md").read_text(), "# Old\n")

    def test_non_notes_and_exempt_paths(self):
        for path in ("file.js", "_attachments/x.md", "System/Archive/y.md"):
            self.assertIsNone(self.check("*** Add File: " + path + "\n+\u2014 [[Missing]]"))
        self.assertIsNone(self.check("*** Add File: ../other.md\n+[[Unrelated]]"))

    def test_no_symlinks_or_closed_walk(self):
        # The closed directory name is a synthetic placeholder used by the kit.
        closed = self.root / "__offlimits"
        closed.mkdir()
        (closed / "Hidden.md").write_text("fixture")
        (self.root / "alias").symlink_to(closed)
        (self.root / "link.md").symlink_to(closed / "Hidden.md")
        real = os.scandir
        with patch("os.scandir", wraps=real) as walk:
            for ref in ("[[Hidden]]", "[[link]]", "`alias/Hidden.md`", "`link.md`"):
                self.assertTrue(self.check("*** Add File: New.md\n+" + ref))
            self.assertFalse(any(Path(c.args[0]).resolve() == closed for c in walk.call_args_list))

    def test_legacy_claude_and_cursor(self):
        for hook, text in (("house_rules", "bad \u2014"), ("verify_refs", "[[Missing]]")):
            for body, should_block in [(text, True), ("[[Old#Section|Alias]]", False)]:
                payload = json.dumps({"tool_input": {"file_path": str(self.root / "New.md"), "content": body}})
                def run(script, *args):
                    return subprocess.run([sys.executable, "-B", KIT / script, *args], input=payload,
                                          text=True, capture_output=True, cwd=self.root,
                                          env=dict(os.environ, CLAUDE_PROJECT_DIR=str(self.root)))
                self.assertEqual(run(".claude/hooks/" + hook + ".py").returncode, 2 if should_block else 0)
                # Cursor reads its own project root. Use a local copy of the adapter and hooks.
                import shutil
                for path in (".cursor/hooks/adapter.py", ".claude/hooks/house_rules.py", ".claude/hooks/verify_refs.py"):
                    dest = self.root / path
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(KIT / path, dest)
                result = run(self.root / ".cursor/hooks/adapter.py", "write")
                self.assertEqual(json.loads(result.stdout)["permission"], "deny" if should_block else "allow")


if __name__ == "__main__":
    unittest.main()

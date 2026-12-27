"""Black-box overlap tests with the offline checker doubles from test_handoff."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest

from test_handoff import Base, NOTE, SCRATCH, WHY, moved


# Hold only the fake reviewer. Its launcher must remain free to accept or refuse other jobs.
WAIT = """
import time
end = time.monotonic() + 20
while not os.path.exists(os.environ['FAKE_SAW'] + '.release'):
    if time.monotonic() >= end: sys.exit(91)
    time.sleep(.02)
"""


class Concurrency(Base):
    def setUp(self):
        super().setUp()
        self.running = {}
        self.tmp = Path(self.d)
        self.notes = Path(self.hq) / "System/Handoffs"
        for name in "abcd":
            (self.notes / f"{name}.md").write_text(NOTE % name)
        self.env.update(TMPDIR=self.d, FAKE_DO="", FAKE_MEANWHILE="")

    def tearDown(self):
        for proc, flag in self.running.values():
            flag.touch()
        for proc, _ in self.running.values():
            self.finish(proc)
        super().tearDown()

    def finish(self, proc):
        try:
            return proc.communicate(timeout=7)[0]
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.communicate()
            self.fail("handoff did not return in time")

    def launch(self, name, *args, hold=False, answer=None, expect=0):
        saw = self.tmp / ("started-" + name)
        env = dict(self.env, FAKE_SAW=str(saw), FAKE_MEANWHILE=WAIT if hold else "",
                   FAKE_SAID=answer or f"Against what [Owner] asked for: result-{name}.\nMust fix: none")
        cmd = [sys.executable, "-B", self.hq + "/.agents/handoff/handoff.py", *args]
        proc = subprocess.Popen(cmd, env=env, cwd=self.hq, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, text=True)
        if hold:
            self.running[name] = (proc, Path(str(saw) + ".release"))
            end = time.monotonic() + 7
            while not saw.exists():
                if proc.poll() is not None:
                    self.fail(self.finish(proc))
                if time.monotonic() > end:
                    self.fail(f"{name} failed to reach its fake reviewer")
                time.sleep(.02)
            return
        out = self.finish(proc)
        self.assertEqual(proc.returncode, expect, out)
        if expect:
            self.assertFalse(saw.exists(), "rejected request started a checker")
        return out

    def release(self, name):
        proc, flag = self.running.pop(name)
        flag.touch()
        out = self.finish(proc)
        self.assertEqual(proc.returncode, 0, out)
        return out

    def note(self, name):
        return "System/Handoffs/" + name + ".md"

    def test_three_codex_slots_and_independent_rounds(self):
        for name in "abc":
            self.launch(name, "codex", self.note(name), hold=True,
                        answer=f"Against what [Owner] asked for: result-{name}.\n"
                               f"LATER | concern {name} | example\nMust fix: none")
        out = self.launch("full", "codex", self.note("d"), expect=1)
        self.assertIn("three", out.lower())
        self.release("b")
        self.launch("d", "codex", self.note("d"), hold=True)
        for proc, flag in self.running.values():
            flag.touch()
        for name in "cad":
            self.release(name)
        for name in "abcd":
            self.assertIn("--again", self.launch("skip-" + name, "codex", self.note(name), expect=1))
            self.launch("again-" + name, "codex", self.note(name), "--again", hold=True)
            if name == "c":
                for key in "abc":
                    self.release("again-" + key)
        self.release("again-d")
        for name in "abcd":
            text = (self.notes / f"{name}.md").read_text()
            self.assertEqual(text.count("# Round 1 - Codex"), 1)
            self.assertEqual(text.count("# Round 2 - Codex"), 1)
            self.assertIn(f"result-{name}.", text)
            self.assertIn(f"result-again-{name}.", text)
            self.assertEqual(text.count("result-"), 2)
            prompt = (self.tmp / ("started-again-" + name)).read_text()
            for key in "abc":
                self.assertEqual(f"concern {key}" in prompt, key == name)

    def test_cancelled_wrapper_does_not_free_a_live_checker(self):
        for name in "abc":
            self.launch(name, "codex", self.note(name), hold=True)
        proc, flag = self.running["a"]
        proc.terminate()
        proc.wait(timeout=5)
        self.assertIn("three", self.launch("busy", "codex", self.note("d"), expect=1).lower())
        self.assertIn("brief", self.launch("dup", "codex", self.note("a"), expect=1).lower())
        flag.touch()
        # The orphan can finish asynchronously. A preflight never starts a new AI.
        end = time.monotonic() + 5
        while True:
            check = subprocess.run([sys.executable, "-B", self.hq + "/.agents/handoff/handoff.py",
                                    "codex", self.note("a"), "--check"], cwd=self.hq,
                                   env=self.env, capture_output=True)
            if not check.returncode:
                break
            self.assertLess(time.monotonic(), end, check.stdout)
            time.sleep(.05)

    def test_same_note_stays_exclusive(self):
        self.launch("first", "codex", self.note("a"), hold=True)
        self.launch("duplicate", "codex", self.note("a"), "--again", expect=1)
        self.launch("other", "claude", self.note("a"), expect=1)
        self.release("first")

    def test_reusing_a_copy_is_refused(self):
        app = self.tmp / "app"
        app.mkdir()
        (app / "x.py").write_text("1")
        lines = subprocess.check_output([sys.executable, "-B", SCRATCH, "make", str(app)],
                                        text=True, timeout=7).splitlines()
        copy, code = lines[0], lines[1].split()[-1]
        if moved():
            self.skipTest(WHY)
        self.env["TMPDIR"] = os.path.realpath(tempfile.gettempdir())      # in a sandbox, macOS answers with TMPDIR
        for name in "ab":
            text = (NOTE % name).replace("# What's done\n", f"# What's done\nFresh reviewer checked: {code}\n")
            (self.notes / f"{name}.md").write_text(text)
        self.launch("first", "codex", self.note("a"), "--copy", copy, hold=True)
        self.launch("second", "codex", self.note("b"), "--copy", copy, expect=1)
        self.release("first")

    def test_double_check_uses_the_full_path(self):
        for name in "ab":
            brief = self.tmp / name / "brief.md"
            brief.parent.mkdir()
            brief.write_text(NOTE % name)
            self.launch(name, "codex", str(brief), "--double-check", hold=True)
        self.launch("duplicate", "codex", str(brief), "--double-check", expect=1)
        for name in "ab":
            self.assertIn(f"result-{name}.", self.release(name))
            self.assertEqual((self.tmp / name / "brief.md").read_text(), NOTE % name)

    def test_one_claude_at_a_time(self):
        self.launch("first", "claude", self.note("a"), hold=True)
        self.launch("second", "claude", self.note("b"), expect=1)
        self.release("first")
        self.launch("after", "claude", self.note("b"))

    def test_draft_uses_a_codex_slot(self):
        draft = self.tmp / "draft.md"
        draft.write_text("Synthetic report.")
        self.env["HQ_JOBS_DRAFTS"] = self.d
        self.launch("report", "draft", "codex", str(draft), hold=True)
        for name in "ab":
            self.launch(name, "codex", self.note(name), hold=True)
        self.assertIn("three", self.launch("busy", "codex", self.note("c"), expect=1).lower())
        self.release("report")
        self.launch("room", "codex", self.note("c"))
        for name in "ab":
            self.release(name)


if __name__ == "__main__":
    unittest.main()

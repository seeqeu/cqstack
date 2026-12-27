"""Run: python3 -B test_checks_first.py"""
import json, os, shutil, subprocess, sys, tempfile, time, unittest
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), "checks_first.py")
iso = lambda t: time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime(t))
U = lambda t, **k: {"type": "user", "message": {"content": t}, **k}
def A(n, at=1000, id="t1", **i): return {"type": "assistant", "timestamp": iso(at), "message": {"content": [{"type": "tool_use", "id": id, "name": n, "input": i}]}}
EDIT = A("Edit", file_path="/x/price.py"); REV = A("Agent", id="r1", subagent_type="reviewer")
MONEY = U("add a staff discount, it's for real invoices"); PLAIN = U("make the header blue")
class T(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.s = folder.name
    def done(self, at, root="/x"):
        with open(self.s + "/done.jsonl", "a") as log:
            log.write(json.dumps({"at": at, "to": "codex", "root": root}) + "\n")
    def go(self, *es, **k):
        f = self.s + "/t"
        with open(f, "w") as transcript:
            for event in es:
                transcript.write(json.dumps(event) + "\n")
        r = subprocess.run([sys.executable, "-B", S], input=json.dumps({"transcript_path": f, **k}), capture_output=True, text=True, env={**os.environ, "HQ_HANDOFF": "", "HQ_CHECKS_COUNT_TEMP": "", "HQ_HANDOFF_STATE": self.s}); self.assertEqual((r.returncode, r.stderr), (0, "")); return json.loads(r.stdout)["reason"] if r.stdout.strip() else ""
    def test_both_skipped(self): w = self.go(MONEY, EDIT); self.assertIn("no fresh", w); self.assertIn("handoff.py now", w)
    def test_both_done(self): self.done(1500); self.assertEqual(self.go(MONEY, EDIT, REV), "")
    def test_calling_it_isnt_proof(self):
        for c in ("handoff.py codex n.md --copy /T/review-a/x", "handoff.py codex n.md --check"): self.assertIn("handoff.py now", self.go(MONEY, EDIT, REV, A("Bash", command="python3 .agents/handoff/" + c)))
    def test_a_change_after_both_needs_both_again(self): self.done(1500); w = self.go(MONEY, EDIT, REV, A("Edit", at=2000, file_path="/x/price.py")); self.assertIn("no fresh", w); self.assertIn("handoff.py now", w); w = self.go(MONEY, EDIT, REV, A("Edit", at=2000, file_path="/x/price.py"), REV); self.assertIn("handoff.py now", w); self.assertNotIn("no fresh", w)
    def test_another_projects_check_doesnt_count(self): self.done(1500, "/other"); self.done(1500, ""); self.done(1500, "/xy"); self.assertIn("handoff.py now", self.go(MONEY, EDIT, REV))
    def test_running_is_still_open(self):
        with open(os.path.join(self.s, "lock"), "w") as lock:
            json.dump({"at": 1500, "to": "codex", "root": "/x"}, lock)
        self.assertIn("handoff.py now", self.go(MONEY, EDIT, REV))
    def test_a_reviewer_that_failed_doesnt_count(self): self.assertIn("no fresh", self.go(PLAIN, EDIT, REV, {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "r1", "is_error": True, "content": "no"}]}}))
    def test_ordinary_code_needs_only_the_reviewer(self): self.assertEqual(self.go(PLAIN, EDIT, REV), ""); w = self.go(PLAIN, EDIT); self.assertIn("no fresh", w); self.assertNotIn("handoff.py", w)
    def test_quick_questions_and_notes_are_left_alone(self): self.assertEqual(self.go(U("what's my invoice total?")), ""); self.assertEqual(self.go(MONEY, A("Write", file_path="/x/a note.md")), ""); self.assertEqual(self.go(MONEY, A("Bash", command="python3 -B test_price.py 2>&1 | tail")), "")
    def test_code_written_through_the_shell_counts(self):
        for c in ("cat >> price.py <<'EOF'\nx\nEOF", "sed -i '' s/a/b/ price.py", "python3 - <<E\nopen('price.py','w').write('x')\nE"): self.assertTrue(self.go(PLAIN, A("Bash", command=c)), c)
    def test_only_this_request(self): self.assertEqual(self.go(MONEY, EDIT, U("thanks, what's the time?")), "")
    def test_messages_from_the_app_arent_a_new_request(self):
        for m in (U("<task-notification>done</task-notification>"), U("Another Claude session sent a message:\n<agent-message>pass</agent-message>"), U("Base directory for this skill: /x"), U("x", isMeta=True), U("x", isSynthetic=True)): self.assertIn("handoff.py now", self.go(MONEY, EDIT, REV, m))
    def test_throwaway_files_dont_count(self):
        for f in ("/private/tmp/claude-501/x/scratchpad/sum.py", "/tmp/a.py", "/var/folders/r8/x/T/a.py"): self.assertEqual(self.go(MONEY, A("Write", file_path=f)), ""); self.assertEqual(self.go(MONEY, A("Bash", command="cat > %s <<E\nx\nE" % f)), "")
    def test_a_summary_of_a_long_chat_isnt_a_new_request(self): S_ = U("summary: money, public, codex", isCompactSummary=True); self.assertIn("handoff.py now", self.go(MONEY, EDIT, REV, S_)); self.assertNotIn("handoff.py", self.go(PLAIN, S_, EDIT))
    def test_shell_edits_are_matched_by_folder(self):
        self.done(1500, "/private/x/app"); self.assertEqual(self.go(MONEY, A("Bash", command="cd /x/app && cat >> price.py <<E\nx\nE"), REV), ""); self.assertEqual(self.go(MONEY, {**A("Bash", command="cat >> price.py <<E\nx\nE"), "cwd": "/x/app"}, REV), ""); self.assertIn("handoff.py now", self.go(MONEY, A("Bash", command="cat >> price.py <<E\nx\nE"), REV))
    def test_a_builder_counts_as_a_change(self): w = self.go(MONEY, A("Agent", id="b", subagent_type="builder")); self.assertIn("no fresh", w); self.assertIn("handoff.py now", w)
    def test_words_typed_part_way_count(self): self.assertIn("handoff.py now", self.go(PLAIN, EDIT, REV, {"type": "attachment", "attachment": {"type": "queued_command", "prompt": "btw this is real money"}}))
    def test_the_checkers_own_work_doesnt_count(self): self.assertEqual(self.go(MONEY, {**EDIT, "isSidechain": True}), "")
    def test_only_once(self): self.assertEqual(self.go(MONEY, EDIT, stop_hook_active=True), "")
    def test_trouble_lets_it_finish(self): self.assertEqual(subprocess.run([sys.executable, "-B", S], input="nope", capture_output=True, text=True).stdout, "")


if __name__ == "__main__":
    unittest.main()

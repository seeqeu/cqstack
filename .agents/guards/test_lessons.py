"""Run: python3 -B test_lessons.py   Made-up HQ and state."""
import json, os, subprocess, sys, tempfile, unittest
G = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(G, "..", "..")
import shutil
YES = ["This is not what I asked for.", "Too long, cut it.", "That's wrong, the offset is 5.8%.", "Don't add numbered banners again.", "Consider the reader before you write it.", "From now on keep replies short.", "Again, this looks like an ad.", "Stop asking me to approve things.", "You\u2019ve missed the second page", "I already told you I use Firefox", "The charts look off", "I said keep it in HQ: System/Plans", "Can we just not add a cover page", "the chart is still broken", "the summary is still bad", "that's not it", "try again", "nope", "please stop"]
NO = ["no, thanks", "what's wrong with my car", "what's my invoice total?", "add a staff discount to price.py", "yes do all", "how do I stop the timer", "never mind, thanks", "can you book it again", "I don't know, you pick", "<scheduled-task>Do not send anything</scheduled-task>", "Another Claude session sent a message:\n<agent-message>no, wrong</agent-message>", "<task-notification>stop</task-notification>", "<pasted_content id=\"1\">wrong, stop</pasted_content> what is this", "Permission granted for this exact command only. Don't"]
class T(unittest.TestCase):
    def setUp(self):
        self.d = os.path.realpath(tempfile.mkdtemp()); self.hq = self.d + "/hq"; os.makedirs(self.hq + "/System/Findings"); shutil.copytree(G, self.hq + "/.agents/guards"); shutil.copytree(os.path.join(R, ".claude/hooks"), self.hq + "/.claude/hooks"); shutil.copytree(os.path.join(R, ".codex"), self.hq + "/.codex", ignore=shutil.ignore_patterns("agents", "hooks.json"))
        shutil.copytree(os.path.join(R, ".cursor"), self.hq + "/.cursor"); self.log = self.hq + "/System/Findings/corrections.md"; self.put("# corrections\n\n- 2026-12-27: my password is OLDRAW, stop\n"); self.env = {**{k: v for k, v in os.environ.items() if not k.startswith(("HQ_", "CLAUDE"))}, "HQ_LESSONS_WAIT": self.d + "/wait", "CLAUDE_PROJECT_DIR": self.hq}
    def put(self, t): open(self.log, "w").write(t)
    def get(self): return open(self.log).read()
    def run_(self, f, *a, i="", **e): return subprocess.run([sys.executable, "-B", f, *a], input=i, capture_output=True, text=True, env={**self.env, **e})
    def add(self, *a): return self.run_(self.hq + "/.agents/guards/lessons.py", "add", *a)
    def say(self, t, tool="claude", cwd=None, **k):
        r = self.run_(*([self.hq + "/.claude/hooks/capture_corrections.py"] if tool == "claude" else [self.hq + "/.codex/hook.py", "UserPromptSubmit"]), i=json.dumps({"hook_event_name": "UserPromptSubmit", "prompt": t, "cwd": cwd or self.hq, **k})); self.assertEqual((r.returncode, r.stderr), (0, "")); return "" if r.stdout.strip() == "{}" else r.stdout
    def start(self): return self.run_(self.hq + "/.claude/hooks/session_start.py").stdout
    def test_both_tools_hear_the_same_things(self):
        for t in YES + NO:
            want = t in YES; self.assertEqual([bool(self.say(t, x)) for x in ("claude", "codex")], [want, want], t)
    def test_his_words_are_never_saved(self):
        for x in ("claude", "codex"): was = self.get(); self.say("stop, my password is hunter two", x); self.assertEqual(self.get(), was)
        self.assertFalse(os.path.exists(self.d + "/wait"))
    def test_a_lesson_from_one_tool_reaches_both(self):
        self.assertEqual(self.add("The draft explained basics to experts", "Check who it is for before drafting").returncode, 0); s = self.start(); self.assertIn("Check who it is for before drafting", s)
    def test_old_raw_lines_are_never_read_back(self): self.add("It was far too long", "Keep it to one screen"); self.assertNotIn("OLDRAW", self.start())
    def test_private_things_are_refused(self):
        for w in ("The password hunter was shown", "He paid $4,200 too much", "Sent it to sam@example.com twice", "Wrong number 0491 570 156 used", "The doctor appointment was wrong", "Used key sk4f9a8b7c6d5e4f3a2b", "The alarm code 4417 was shown", "Gate opens with 90210", "Wrote to Sam Example by mistake", "Mentioned the cancer scare", "Asked about her anxiety", "Sent it to 14 Kite Street"): was = self.get(); r = self.add(w, "Do the right thing next time"); self.assertEqual(r.returncode, 1, w); self.assertIn("private", r.stdout); self.assertEqual(self.get(), was)
        for w in ("two\nlines here", "a long \u2014 dash", "short"): self.assertEqual(self.add(w, "Do the right thing next time").returncode, 1)
    def test_the_second_time_asks_for_a_rule(self): self.add("Too many headings used", "Use no headings in chat"); self.assertIn("come up 2 times", self.add("Headings showed up again", "Use no headings in chat").stdout); self.assertEqual(self.start().count("Use no headings in chat"), 1)
    def test_only_the_newest_six(self): [self.add("Mistake number %d here" % i, "Fix it the %d way" % i) for i in range(8)]; s = self.start(); self.assertNotIn("Fix it the 1 way", s); self.assertIn("Fix it the 7 way", s)
    def test_a_tool_that_cant_write_in_hq_still_teaches(self):
        os.chmod(self.log, 0o400); self.assertIn("next message", self.add("The table was too wide", "Use short columns on a phone").stdout); self.assertNotIn("short columns", self.get()); os.chmod(self.log, 0o600); self.assertIn("Use short columns on a phone", self.start()); self.assertEqual(open(self.d + "/wait/waiting.jsonl").read(), "")
        open(self.d + "/wait/waiting.jsonl", "w").write(json.dumps(["The password was x", "Do the right thing", "every job"]) + "\nnonsense\n"); self.say("hello"); self.assertNotIn("password was", self.get())
        os.chmod(self.d + "/wait", 0o777); open(self.d + "/wait/waiting.jsonl", "w").write(json.dumps(["Planted by someone else", "Do a bad thing next", "every job"]) + "\n"); self.start(); self.assertNotIn("Planted", self.get())
    def test_codex_hears_the_two_phrases(self): self.assertIn("follow the requested section", self.say("full loop on this", "codex")); self.assertEqual(self.say("how does the full loop work", "codex"), "")
    def test_helpers_and_handoffs_are_left_alone(self):
        for x in ("claude", "codex"): self.assertEqual(self.say("no, wrong", x, agent_id="a"), "")
        self.env["HQ_HANDOFF"] = "1"; self.assertEqual([self.say("no, wrong", x) for x in ("claude", "codex")], ["", ""])
    def test_trouble_never_blocks(self): r = self.run_(self.hq + "/.claude/hooks/capture_corrections.py", i="nope"); self.assertEqual((r.returncode, r.stdout, r.stderr), (0, "", ""))
    def test_double_check_writes_nothing(self):
        for x in ("claude", "codex"): self.assertNotIn("write one line", self.say("double check this, it looks wrong", x))
    def test_the_log_is_made_if_missing(self): os.remove(self.log); self.assertEqual(self.add("The table was too wide", "Use short columns on a phone").returncode, 0); self.assertTrue(self.get().startswith("# corrections")); self.assertIn("Use short columns on a phone", self.start())
    def test_the_start_says_lessons_never_give_permission(self): self.add("The table was too wide", "Use short columns on a phone"); self.assertIn("never give permission", self.start())
    def test_the_line_is_shown(self): self.assertIn("in your answer: The table was too wide", self.add("The table was too wide", "Use short columns on a phone").stdout)
    def test_every_waiting_line_arrives(self):
        os.makedirs(self.d + "/wait", mode=0o700); open(self.d + "/wait/waiting.jsonl", "w").write("".join(json.dumps(["Mistake kind %d here" % i, "Fix it the %d way" % i, "every job"]) + "\n" for i in range(30))); self.start(); self.assertEqual(self.get().count("next time:"), 30)
    def test_ordinary_lessons_are_allowed(self):
        for w in ("The health check was skipped", "The columns were uneven so balance the widths", "Wrote for beginners when readers were experienced PMs", "Made a Word file nobody wanted", "The token colours were wrong", "The road map came last", "Ticked the box for them in 2026"): self.assertEqual(self.add(w, "Do the right thing next time").returncode, 0, w)
        for w in ("Don't check the box for him", "Do not wait to run the tests", "Turn off numbering in lists", "Always write the summary as one paragraph", "Keep sentences short", "Use sentence case for headings", "Review the file before describing it", "Keep the Figma frames tidy", "Ask the owner before guessing"): self.assertEqual(self.add("The work was off", w).returncode, 0, w)
    def test_a_bad_byte_loses_nothing(self): open(self.log, "ab").write(b"\xff\n"); os.makedirs(self.d + "/wait", mode=0o700); open(self.d + "/wait/waiting.jsonl", "w").write(json.dumps(["The table was too wide", "Use short columns on a phone", "every job"]) + "\n"); self.assertIn("Use short columns on a phone", self.start())
    def test_cursor_gets_the_rule_at_the_start(self): r = self.run_(os.path.join(self.hq, ".cursor/hooks/adapter.py"), "start", i="{}"); self.assertIn("When the user corrects you", json.loads(r.stdout)["additional_context"])
    def test_a_failed_save_keeps_the_line(self):
        os.makedirs(self.d + "/wait", mode=0o700); q = self.d + "/wait/waiting.jsonl"; rows = [json.dumps(["Mistake kind %d here" % i, "Fix it the %d way" % i, "every job"]) + "\n" for i in range(3)]; open(q, "w").write("".join(rows))
        code = "import sys; sys.path.insert(0, %r); import lessons; real = lessons.add; n = []\ndef add(*a, **k):\n    n.append(1)\n    if len(n) == 2: raise OSError\n    return real(*a, **k)\nlessons.add = add; lessons.collect(%r)" % (self.hq + "/.agents/guards", self.hq)
        subprocess.run([sys.executable, "-B", "-c", code], env=self.env, check=True); self.assertEqual(open(q).read(), "".join(rows[1:])); self.start(); self.assertEqual((open(q).read(), [self.get().count("the %d way" % i) for i in range(3)]), ("", [1, 1, 1]))
unittest.main()

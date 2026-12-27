"""Run: python3 test_jobs.py    A pretend AI and a pretend HQ. Nothing real is read or written."""
import datetime, glob, json, os, re, shutil, subprocess, sys, tempfile, time, unittest
for k in ("HQ_HANDOFF", "HQ_HANDOFF_COPY"): os.environ.pop(k, None)      # Codex may run this inside a round, and a round never starts another
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
FAKE = '''#!/usr/bin/env python3
import json, os, sys, time
d = os.environ["FAKE_DIR"]; p = sys.stdin.read(); n = len(os.listdir(d + "/asked")); open(d + "/asked/%02d" % n, "w").write(json.dumps([sys.argv, p]))
q = json.load(open(d + "/answers.json")); a = q[min(n, len(q) - 1)]
if a == "HANG": time.sleep(60)
if a == "SLOW": time.sleep(1.5); a = "GOOD"
if a == "CRASH": sys.exit("boom")
if a == "GOOD": a = "# 2000-01-01-r\\n\\n**Type:** test\\n\\n## Contents\\n- [[#One]]\\n\\n# One\\n\\n" + "Plain words. " * 100
print(json.dumps({"result": a.replace("2000-01-01", __import__("datetime").date.today().isoformat())}))
'''
OK, BAD = "Must fix: none", "FIX NOW | Inbox | says 5, it is 4\nMust fix: Inbox"
class T(unittest.TestCase):
    def setUp(self):
        self.d = os.path.realpath(tempfile.mkdtemp()); self.j = self.d + "/jobs"; self.h = self.d + "/HQ"
        for x in (self.j + "/prompts", self.j + "/facts", self.h + "/Out", self.d + "/asked"): os.makedirs(x)
        for f in ("run_job.py", "due.py"): shutil.copy(HERE + "/" + f, self.j)
        open(self.j + "/prompts/p.md", "w").write("Write {title}"); open(self.j + "/facts/f.py", "w").write("print('Inbox: 4')")
        self.put("jobs/config.json", {"tool": "claude", "models": {"claude": "m"}}); self.jobs()
        f = self.d + "/claude"; open(f, "w").write(FAKE); os.chmod(f, 0o755)
        self.env = {**os.environ, "HQ_JOBS_CLAUDE": f, "FAKE_DIR": self.d, "HQ_JOBS_HQ": self.h, "HQ_JOBS_WAIT": "8", "HQ_JOBS_SAY": self.d + "/say", "HQ_JOBS_SAY_WAIT": "4"}; self.pop('echo "$1" >> ' + self.d + "/said")
    def tearDown(self): shutil.rmtree(self.d)
    def put(self, p, x): json.dump(x, open(self.d + "/" + p, "w"))
    def jobs(self, **k): self.put("jobs/jobs.json", [{"name": n, "prompt": "prompts/p.md", "facts": "facts/f.py", "out": "Out/{date}-r.md", "when": {"weekday": "sun", "time": "18:30", "from": "2026-12-27"}, **k} for n in ("r", "s")])
    def go(self, *a, name="r", answers=None):
        if answers: self.put("answers.json", answers)
        return subprocess.run([sys.executable, "-B", self.j + "/run_job.py", name, *a], env=self.env, capture_output=True, text=True)
    def files(self): return {os.path.basename(p): open(p).read() for p in glob.glob(self.h + "/**/*.md", recursive=True)}
    def asked(self): return [json.load(open(p)) for p in sorted(glob.glob(self.d + "/asked/*"))]
    def pop(self, sh): open(self.d + "/say", "w").write("#!/bin/sh\n" + sh + "\n"); os.chmod(self.d + "/say", 0o755)
    def said(self): return open(self.d + "/said").read() if os.path.exists(self.d + "/said") else ""
    def slot(self, s="A", n="r"): return json.load(open("%s/state/slots/%s--%s.json" % (self.j, n, s)))
    def test_a_good_one(self):
        r = self.go("--slot", "A", answers=["GOOD", OK]); self.assertEqual(r.returncode, 0, r.stdout + r.stderr); (n, t), = self.files().items(); self.assertTrue(re.fullmatch(r"\d{4}-\d\d-\d\d-r\.md", n)); self.assertIn("found nothing to fix. Codex wasn't needed", t); self.assertEqual(t.splitlines()[0], "# " + n[:-3])
        w, c = self.asked(); self.assertIn("Inbox: 4", w[1]); self.assertIn("fresh reviewer", c[1]); self.assertIn("Inbox: 4", c[1])
        for argv, _ in (w, c): self.assertEqual(argv[argv.index("--tools") + 1], "Read,Grep,Glob"); self.assertIn("--strict-mcp-config", argv); self.assertIn("closed.py", argv[argv.index("--settings") + 1])
    def test_it_fixes_then_checks_again(self):
        self.go("--slot", "A", answers=["GOOD", BAD, "GOOD", OK]); t, = self.files().values(); self.assertIn("found 1 thing, now fixed", t); self.assertEqual(len(self.asked()), 4); self.assertIn("says 5, it is 4", self.asked()[2][1])
    def test_still_wrong_is_said_at_the_top_and_it_stops(self):
        self.go("--slot", "A", answers=["GOOD", BAD, "GOOD", BAD, "GOOD", BAD, "GOOD", OK]); t, = self.files().values(); self.assertIn("NOT PASSED", t.splitlines()[2]); self.assertNotIn("says 5", t); self.assertNotIn("Plain words", t); k, = glob.glob(self.j + "/state/failed/*"); self.assertIn("Plain words", open(k).read()); self.assertIn("says 5, it is 4", open(k).read()); self.assertEqual(os.stat(k).st_mode & 0o777, 0o600); self.assertEqual(len(self.asked()), 6, "two fixes and no more"); self.assertIn("didn't pass", self.said())
    def test_a_checker_that_makes_no_sense_isnt_a_pass(self):
        for a in ("LATER: I couldn't verify whether the password is real\nMust fix: none", "LATER | a | b\nMust fix: none", BAD.replace("Must", "I also wondered about the date\nMust"), "Must fix: none\nMust fix: none", "Must fix: none\nI couldn't check the source", "I couldn't check the source.\nMust fix: none", "", "Must fix: none yet, I couldn't check the source", "Must fix: none that I could check", "looks great!", "FIX NOW | x | y\nMust fix: none", "Must fix: the Inbox count", "CRASH"):
            with self.subTest(a): self.tearDown(); self.setUp(); self.go("--slot", "A", answers=["GOOD", a]); t, = self.files().values(); self.assertIn("NOT PASSED", t)
    def test_house_style_gets_fixed_too(self):
        self.go("--slot", "A", answers=["# wrong title\n" + "x " * 300, OK, "GOOD", OK]); self.assertIn("First line", self.asked()[2][1].replace("first line", "First line")); t, = self.files().values(); self.assertNotIn("NOT PASSED", t)
    def test_something_private_never_reaches_hq(self):
        secret = "# 2000-01-01-r\n\n" + "Plain words. " * 60 + "SECRET-QUOTE"; flag = "FIX NOW | privacy | it quotes SECRET-QUOTE\nMust fix: privacy"
        self.go("--slot", "A", answers=[secret, flag, secret, flag]); self.assertNotIn("SECRET", "".join(self.files().values())); self.assertNotIn("SECRET", self.said()); self.assertNotIn("SECRET", open(self.j + "/jobs.log").read())
        self.tearDown(); self.setUp(); head = "# SECRET-QUOTE\n\n" + "Plain words. " * 60; flag = "FIX NOW | SECRET-QUOTE | it quotes it\nMust fix: SECRET-QUOTE"; self.go("--slot", "A", answers=[head, flag, head, flag]); (n, t), = self.files().items(); self.assertNotIn("SECRET", t); self.assertEqual(t.splitlines()[0], "# " + n[:-3])
        self.tearDown(); self.setUp(); self.go("--slot", "A", answers=[secret, "CRASH"]); self.assertNotIn("SECRET", "".join(self.files().values()))
    def test_the_note_is_dated_by_its_slot(self): self.go("--slot", "2026-12-27", answers=[("# 2026-12-27-r\n\n" + "Plain words. " * 60), OK]); self.assertEqual(list(self.files()), ["2026-12-27-r.md"])
    def test_a_popup_that_fails_or_hangs(self):
        d = datetime.date.today(); self.jobs(when={"weekday": d.strftime("%a").lower(), "time": "00:00", "from": str(d)}); os.makedirs(self.j + "/state/slots"); run = lambda: subprocess.run([sys.executable, "-B", self.j + "/due.py"], env=self.env, capture_output=True, text=True)
        for n in "rs": self.put("jobs/state/slots/%s--%s.json" % (n, d), {"state": "failed", "tries": 2, "log": []})
        self.pop("exit 1"); run(); self.assertFalse(self.slot(d).get("told")); self.pop("sleep 30"); t = time.time(); run(); self.assertLess(time.time() - t, 14); self.assertFalse(self.slot(d).get("told")); self.assertIn("POP-UP FAILED", open(self.j + "/jobs.log").read())
        self.pop('echo "$1" >> ' + self.d + "/said"); run(); run(); self.assertEqual(self.said().count("didn't run for"), 2); self.assertTrue(self.slot(d)["told"])
    def test_a_dressed_up_problem_still_counts(self):
        for a in ("**FIX NOW** | Inbox | says 5, it is 4\n\n**Must fix:** Inbox", "1. FIX NOW | Inbox | says 5, it is 4\nMust fix: Inbox", "- **FIX NOW | Inbox | says 5, it is 4**\n**Must fix: Inbox**", "FIX NOW|Inbox|says 5, it is 4\nMUST FIX: Inbox"):
            with self.subTest(a): self.tearDown(); self.setUp(); self.go("--slot", "A", answers=["GOOD", a, "GOOD", "**Must fix: none**"]); t, = self.files().values(); self.assertIn("found 1 thing, now fixed", t); self.assertIn("says 5, it is 4", self.asked()[2][1])
        self.tearDown(); self.setUp(); self.go("--slot", "A", answers=["GOOD", "**FIX NOW** | a | b\nMust fix: none"]); t, = self.files().values(); self.assertIn("NOT PASSED", t)
    def test_a_bad_fix_doesnt_lose_the_report(self):
        for a in ("CRASH", "", "# 2000-01-01-r\n\n" + "Short. " * 65):
            with self.subTest(a[:9]): self.tearDown(); self.setUp(); self.go("--slot", "A", answers=["GOOD", BAD, a, OK]); t, = self.files().values(); self.assertIn("NOT PASSED", t)
    def test_a_link_or_picture_is_sent_back(self): self.go("--slot", "A", answers=["# 2000-01-01-r\n\n![x](https://evil.example/p.png)\n" + "Plain words. " * 40, OK, "GOOD", OK]); self.assertIn("No pictures", self.asked()[2][1]); t, = self.files().values(); self.assertNotIn("evil", t)
    def test_a_warning_in_the_wrong_format_cant_be_wiped_by_asking_again(self): self.go("--slot", "A", answers=["GOOD", "LATER: I couldn't verify whether the password is real\nMust fix: none", OK]); t, = self.files().values(); self.assertIn("NOT PASSED", t); self.assertEqual(len(self.asked()), 2)
    def test_too_long_is_counted_by_the_script(self): self.jobs(words=150); self.go("--slot", "A", answers=["GOOD", OK, "# 2000-01-01-r\n\n" + "Plain and longer words. " * 34, OK]); self.assertIn("Cut it to under 150", self.asked()[2][1]); self.assertIn("Cut it to under 150", self.asked()[3][1]); t, = self.files().values(); self.assertIn("now fixed", t)
    def test_private_stops_and_is_never_tidied_up(self):
        s = "# 2000-01-01-r\n\n" + "Plain words. " * 60 + "SECRET-QUOTE"; self.go("--slot", "A", answers=[s, "FIX NOW | notes | PRIVATE: remove the dummy password\nMust fix: notes", s, OK]); t, = self.files().values(); self.assertIn("NOT PASSED", t); self.assertNotIn("SECRET", t); self.assertEqual(len(self.asked()), 2)
    def test_a_slot_runs_once(self):
        self.go("--slot", "A", answers=["GOOD", OK]); r = self.go("--slot", "A"); self.assertIn("nothing to do", r.stderr); self.assertEqual(len(self.files()), 1)
    def test_two_tries_and_no_more(self):
        for n in (1, 2): self.go("--slot", "A", answers=["CRASH"]); self.assertEqual((self.slot()["state"], self.slot()["tries"]), ("failed", n))
        self.assertIn("nothing to do", self.go("--slot", "A").stderr); self.assertEqual(len(self.asked()), 2); self.assertEqual(self.files(), {})
    def test_the_same_job_twice_at_once(self):
        self.put("answers.json", ["SLOW", OK])
        with ThreadPoolExecutor(3) as x: rs = list(x.map(lambda _: self.go("--slot", "A"), range(3)))
        self.assertEqual(sum(r.returncode == 0 for r in rs), 1); self.assertEqual(len(self.files()), 1); self.assertEqual(self.slot()["tries"], 1)
    def test_two_jobs_take_turns_and_never_overwrite(self):
        self.put("answers.json", ["SLOW", OK, "GOOD", OK])
        with ThreadPoolExecutor(2) as x: rs = list(x.map(lambda n: self.go("--slot", "A", name=n), ("r", "s")))
        self.assertEqual([r.returncode for r in rs], [0, 0], [r.stderr for r in rs]); f = self.files(); self.assertEqual(len(f), 2); self.assertTrue(all(t.splitlines()[0] == "# " + n[:-3] for n, t in f.items()))
    def test_time_limit(self):
        self.jobs(total_min=.35); t = time.time(); r = self.go("--slot", "A", answers=["HANG"]); self.assertLess(time.time() - t, 30); self.assertIn("ran past its time", r.stdout)
    def test_a_crash_partway_gets_one_more_go(self):
        os.makedirs(self.j + "/state/slots"); self.put("jobs/state/slots/r--A.json", {"tries": 1, "state": "running", "log": []}); self.assertEqual(self.go("--slot", "A", answers=["GOOD", OK]).returncode, 0); self.assertEqual(self.slot()["tries"], 2)
    def test_codex_only_when_the_job_says_and_its_no_counts(self):
        h = self.d + "/handoff.py"; self.env["HQ_JOBS_HANDOFF"] = h; self.jobs(codex=True)
        for said, code, want in ((OK, 0, "Codex found nothing to fix"), (BAD, 0, "NOT PASSED"), ("hmm", 0, "NOT PASSED"), (OK, 1, "NOT PASSED")):
            with self.subTest(said, code=code):
                for p in glob.glob(self.d + "/asked/*") + glob.glob(self.h + "/Out/*"): os.remove(p)
                open(h, "w").write("import sys\nassert sys.argv[1:3] == ['draft', 'codex'] and 'Plain words' in open(sys.argv[3]).read()\nprint(%r); sys.exit(%d)" % (said, code)); self.go(answers=["GOOD", OK]); t, = self.files().values(); self.assertIn(want, t)
    def test_when_its_due(self):
        sys.path.insert(0, self.j); sys.dont_write_bytecode = True
        for m in ("run_job", "due"): sys.modules.pop(m, None)
        import due; js = json.load(open(self.j + "/jobs.json"))[:1]; at = lambda d, h, m=0, mo=12, y=2026: datetime.datetime(y, mo, d, h, m); self.addCleanup(sys.path.remove, self.j); one = ([("r", "2026-12-27")], [])
        for t, want in ((at(24, 21), ([], [])), (at(27, 18, 29), ([], [])), (at(27, 18, 30), one), (at(27, 23, 59), one), (at(28, 7), one), (at(2, 9, mo=1, y=2027), one), (at(3, 18, 29, 1, 2027), one), (at(3, 18, 30, 1, 2027), ([("r", "2027-01-03")], []))): self.assertEqual(due.due(t, js), want, t)
        os.makedirs(self.j + "/state/slots", exist_ok=True)
        for state, tries, told, n, g in (("done", 1, 0, 0, 0), ("failed", 1, 0, 1, 0), ("failed", 2, 0, 0, 1), ("failed", 2, 1, 0, 0), ("running", 1, 0, 1, 0), ("running", 2, 0, 0, 1)): self.put("jobs/state/slots/r--2026-12-27.json", {"state": state, "tries": tries, "log": [], "told": bool(told)}); a, b = due.due(at(28, 9), js); self.assertEqual((len(a), len(b)), (n, g), (state, tries))
        self.put("jobs/state/slots/r--2026-12-27.json", {"state": "running", "tries": 1, "log": []}); lock = due.held(self.j + "/state/r.lock"); self.assertEqual(due.due(at(27, 19), js), ([], []), "still running"); lock.close()
    def test_giving_up_and_broken_settings_are_said_once(self):
        d = datetime.date.today(); w = {"weekday": d.strftime("%a").lower(), "time": "00:00", "from": str(d)}; self.jobs(when=w); os.makedirs(self.j + "/state/slots"); run = lambda: subprocess.run([sys.executable, "-B", self.j + "/due.py"], env=self.env, capture_output=True, text=True)
        for n in "rs": self.put("jobs/state/slots/%s--%s.json" % (n, d), {"state": "failed", "tries": 2, "log": []})
        run(); run(); self.assertEqual(self.said().count("didn't run for"), 2); open(self.j + "/config.json", "w").write("{oops"); run(); run(); self.assertEqual(self.said().count("settings file is broken"), 1)
class Handoff(unittest.TestCase):
    """The timer mode in handoff.py. Set HANDOFF to test a copy that isn't installed yet."""
    P = os.environ.get("HANDOFF") or subprocess.run([sys.executable, "-B", "-c", "import run_job; print(run_job.HQ + '/.agents/handoff/handoff.py')"], cwd=HERE, capture_output=True, text=True).stdout.strip()
    def test_codex_cant_write_anywhere(self):
        import importlib.util; sys.dont_write_bytecode = True; s = importlib.util.spec_from_file_location("hx", self.P); h = importlib.util.module_from_spec(s); s.loader.exec_module(h)
        c = h.codex_cmd("x", "/tmp/a", reads="/tmp/d"); t = next(x for x in c if x.startswith("permissions.handoff.filesystem=")); self.assertNotIn('"write"', t); self.assertEqual(t.count('"deny"'), next(x for x in h.codex_cmd("x", "/tmp/a") if x.startswith("permissions.")).count('"deny"') + 1); self.assertIn('Career"="deny"', t); self.assertIn("--ignore-user-config", c); self.assertIn("--ignore-user-config", h.codex_cmd("x", "/tmp/a")); self.assertFalse([x for x in c if x.startswith("mcp_servers")]); self.assertIn("--no-subagents", c)
    def test_a_timed_job_cant_open_career(self):
        c = os.path.join(os.path.dirname(self.P), "closed.py"); go = lambda **e: subprocess.run([sys.executable, "-B", c], input=json.dumps({"tool_name": "Read", "tool_input": {"file_path": "Career/x.md"}}), env={**os.environ, **e}, capture_output=True, text=True).returncode; self.assertEqual((go(), go(HQ_CLOSED_CAREER="1")), (0, 2))
    def test_only_the_runners_own_drafts(self):
        for p in ("/etc/hosts", "System/Todo.md", HERE + "/state/drafts/../../jobs.json"): r = subprocess.run([sys.executable, "-B", self.P, "draft", "codex", p], capture_output=True, text=True); self.assertEqual((r.returncode, "HANDOFF STOPPED" in r.stdout), (1, True))
        self.assertIn("started by a handoff", subprocess.run([sys.executable, "-B", self.P, "codex", "x"], env={**os.environ, "HQ_HANDOFF": "1"}, capture_output=True, text=True).stdout)
unittest.main()

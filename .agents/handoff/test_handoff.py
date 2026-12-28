"""Run: python3 -B test_handoff.py   Set HANDOFF_DIR to test another copy. Fake HQ, fake Codex, fake Claude. No AI starts.
Optional: set TEST_CODEX_SANDBOX to an installed Codex executable to check permissions without AI or internet."""
import json, os, shutil, stat, subprocess, sys, tempfile, unittest
D = os.environ.get("HANDOFF_DIR") or os.path.dirname(os.path.abspath(__file__))
SCRATCH = os.environ.get("SCRATCH") or os.path.join(D, "..", "review", "scratch.py")
REAL = os.environ.get("TEST_CODEX_SANDBOX", "")
def moved():
    """True where a sandbox or TMPDIR has moved the temp folder. handoff.py rightly refuses a copy from there, so those tests can't run."""
    if sys.platform != "darwin": return False
    home = subprocess.run(["/usr/bin/getconf", "DARWIN_USER_TEMP_DIR"], capture_output=True, text=True).stdout.strip()
    return bool(home) and os.path.realpath(tempfile.gettempdir()) != os.path.realpath(home)      # never looks at where scratch.py put things, or a broken scratch.py would only skip
WHY = "the temp folder is moved here, so a copy can't be trusted. Run it outside the sandbox"
NOTE = '# n\n\n# Goal\n\n"Check this properly for me please"\n\n# What\'s done\n\nx\n\n# Files touched\n\n%s\n\n# Decisions\n\nx\n\n# What\'s next\n\nDoes this still do what [Owner] asked for?\n\n# What not to do\n\nx\n'
FAKE = '''#!/usr/bin/python3
import json, os, subprocess, sys
a = sys.argv[1:]; hq = os.environ["FAKE_HQ"]; do = os.environ.get("FAKE_DO", "")
if a[0] == "sandbox":
    if do == "broken": sys.exit(2)
    i = a.index("--"); n = os.path.basename; open_ = [x for x in a[i+5:] if n(x).startswith("handoff-") or n(os.path.dirname(x)).startswith("review-")]      # the folder itself, so a test vault sitting inside a real one isn't mistaken for it
    if do == "leaky": open_.append(a[i+5])
    for p in open_: print("OPEN " + p)
    if do != "nopython": print("PYTHON")
    print("END"); sys.exit(0)
open(os.environ["FAKE_SAW"], "w").write(json.dumps({"args": a, "tmp": os.environ.get("TMPDIR"), "copy": os.environ.get("HQ_HANDOFF_COPY")}))
exec(os.environ.get("FAKE_MEANWHILE", ""))
said = os.environ.get("FAKE_SAID") or "Against what [Owner] asked for: yes.\\nMust fix: none"
if a[0] == "exec":
    if do == "ran": print(json.dumps({"type": "item.completed", "item": {"type": "command_execution", "command": "python3 test_x.py", "exit_code": 1}}))
    if do == "long": print(json.dumps({"type": "item.completed", "item": {"type": "command_execution", "command": "/bin/zsh -lc \\"" + "echo padding; " * 30 + "python3 test_x.py --last\\"", "exit_code": 1}}))
    if do != "mute": print(json.dumps({"type": "turn.completed"}))
    if do == "claims": said = "I ran every test and they all passed.\\n" + said
    open(a[a.index("-o") + 1], "w").write(said)
else: print(said)
'''
class Base(unittest.TestCase):
    def setUp(self):
        self.d = os.path.realpath(tempfile.mkdtemp(prefix="hotest-")); self.hq = self.d + "/HQvault"; h = self.hq + "/.agents/handoff"
        os.makedirs(h); os.makedirs(self.hq + "/System/Handoffs"); os.makedirs(self.hq + "/Life")
        for f in ("handoff.py", "closed.py"): shutil.copy(os.path.join(D, f), h)
        os.makedirs(self.hq + "/.agents/review"); shutil.copy(SCRATCH, self.hq + "/.agents/review/scratch.py")
        for p, t in (("AGENTS.md", "rules v1\n"), ("Life/a.md", "one\n"), ("Life/b.md", "two\n"), ("System/Handoffs/n.md", NOTE % "x")): self.put(p, t)
        self.fake = self.d + "/fake"; open(self.fake, "w").write(FAKE); os.chmod(self.fake, 0o755)
        self.env = {**{k: v for k, v in os.environ.items() if not k.startswith("HQ_") and k != "CODEX_SANDBOX"}, "HQ_HANDOFF_STATE": self.d + "/state", "HQ_HANDOFF_CODEX": self.fake, "HQ_HANDOFF_CLAUDE": self.fake, "FAKE_HQ": self.hq, "FAKE_SAW": self.d + "/saw"}
    def tearDown(self):
        shutil.rmtree(self.d)
    def put(self, p, t): open(os.path.join(self.hq, p), "w").write(t)
    def get(self, p): return open(os.path.join(self.hq, p)).read()
    def go(self, to="codex", *more, meanwhile="", do="", reviewed=True, **env):
        if reviewed and "--copy" in more and os.path.isfile(os.path.join(os.path.dirname(more[-1]), "before.json")):      # the lead writes down what its reviewer saw
            import re; c = subprocess.run([sys.executable, "-B", SCRATCH, "code", more[-1]], capture_output=True, text=True).stdout.strip(); t = re.sub(r"Fresh reviewer checked: .*\n", "", self.get("System/Handoffs/n.md")); self.put("System/Handoffs/n.md", t.replace("# What's done\n\n", "# What's done\n\nFresh reviewer checked: %s\n" % c))
        return subprocess.run([sys.executable, "-B", self.hq + "/.agents/handoff/handoff.py", to, "System/Handoffs/n.md", *more], env={**self.env, "FAKE_MEANWHILE": meanwhile, "FAKE_DO": do, **env}, capture_output=True, text=True)
    def saw(self): return json.load(open(self.d + "/saw"))
    def copy(self):
        p = self.d + "/app"; os.makedirs(p, exist_ok=True); open(p + "/x.py", "w").write("1\n"); r = subprocess.run([sys.executable, "-B", SCRATCH, "make", p], capture_output=True, text=True); self.assertEqual(r.returncode, 0, r.stdout); c = os.path.realpath(r.stdout.splitlines()[0])
        if moved(): self.skipTest(WHY)
        return c
W = "open(hq + '/%s', 'w').write(%r)"
class Edits(Base):
    """Someone else is working in HQ while a round runs."""
    def test_a_new_note_name_keeps_the_count(self):
        import shutil; bad = "Against what [Owner] asked for: no.\nFIX NOW | A | b\nMust fix: A"; self.assertNotIn("STOP PATCHING", self.go("codex", "--copy", self.copy(), FAKE_SAID=bad).stdout); os.rename(self.hq + "/System/Handoffs/n.md", self.d + "/old.md")
        shutil.copy(self.d + "/old.md", self.hq + "/System/Handoffs/other.md"); open(self.d + "/app/x.py", "w").write("2\n"); r = subprocess.run([sys.executable, "-B", SCRATCH, "make", self.d + "/app"], capture_output=True, text=True); c = os.path.realpath(r.stdout.splitlines()[0]); code = subprocess.run([sys.executable, "-B", SCRATCH, "code", c], capture_output=True, text=True).stdout.strip()
        import re; f = self.hq + "/System/Handoffs/other.md"; s = re.sub(r"Fresh reviewer checked: .*", "Fresh reviewer checked: " + code, open(f).read()); s = s.split("# Round 1")[0]; open(f, "w").write(s); r = subprocess.run([sys.executable, "-B", self.hq + "/.agents/handoff/handoff.py", "codex", "System/Handoffs/other.md", "--copy", c], env={**self.env, "FAKE_MEANWHILE": "", "FAKE_DO": "", "FAKE_SAID": bad}, capture_output=True, text=True); self.assertIn("STOP PATCHING", r.stdout, r.stdout + r.stderr)
    def test_two_checkers_on_one_version_count_once(self):
        bad = "Against what [Owner] asked for: no.\nFIX NOW | A | b\nMust fix: A"; self.go(FAKE_SAID=bad); self.assertNotIn("STOP PATCHING", self.go(FAKE_SAID=bad).stdout)
    def test_two_failed_versions_running_say_stop(self):
        import importlib.util, os; q = importlib.util.spec_from_file_location("h", os.path.join(os.path.dirname(os.path.abspath(__file__)), "handoff.py")); h = importlib.util.module_from_spec(q); q.loader.exec_module(h)
        def run(*rounds): past = []; return ["STOP PATCHING" in h.verdict("FIX NOW | %s | x" % part if part else "all good", not part, past, "", code) for part, code in rounds]
        self.assertEqual(run(("Buys", "v1"), ("Super", "v2")), [False, True])      # the names never have to match
        self.assertEqual(run(("Buys", "v1"), ("Super", "v1"), ("", "v2"), ("Buys", "v3")), [False] * 4)      # two halves of one version count once, and a pass starts again
    def test_an_edit_to_the_rules_stays(self):
        for to in ("codex", "claude"):
            self.go(to, meanwhile=W % ("AGENTS.md", "rules v2, by another chat\n")); self.assertEqual(self.get("AGENTS.md"), "rules v2, by another chat\n"); self.assertIn("AGENTS.md", self.get("System/Handoffs/n.md").split("by anyone:")[-1]); self.put("AGENTS.md", "rules v1\n")
    def test_a_new_rule_file_stays(self): self.go(meanwhile=W % ("Life/AGENTS.md", "new\n")); self.assertEqual(self.get("Life/AGENTS.md"), "new\n")
    def test_a_deleted_note_stays_deleted_and_is_named(self):
        self.go(meanwhile="os.remove(hq + '/Life/b.md')"); self.assertFalse(os.path.exists(self.hq + "/Life/b.md")); self.assertIn("left deleted: `Life/b.md`", self.get("System/Handoffs/n.md"))
    def test_a_moved_note_isnt_doubled(self):
        self.go(meanwhile="os.rename(hq + '/Life/b.md', hq + '/Life/c.md')"); self.assertEqual(sorted(os.listdir(self.hq + "/Life")), ["a.md", "c.md"])
    def test_an_edit_to_the_handoff_note_stays_and_the_answer_is_added(self):
        self.go(meanwhile="open(hq + '/System/Handoffs/n.md', 'a').write('OWNER ADDED THIS')"); t = self.get("System/Handoffs/n.md"); self.assertIn("OWNER ADDED THIS", t); self.assertIn("Must fix: none", t); self.assertIn("edited during the round", t)
    def test_a_deleted_handoff_note_stays_gone_and_the_answer_is_kept(self):
        r = self.go(meanwhile="os.remove(hq + '/System/Handoffs/n.md')"); self.assertFalse(os.path.exists(self.hq + "/System/Handoffs/n.md")); a = os.listdir(self.d + "/state/answers"); self.assertEqual(len(a), 1); self.assertIn("Must fix: none", open(self.d + "/state/answers/" + a[0]).read()); self.assertIn("left alone", r.stdout)
    def test_stale_brief_never_returns_success(self):
        for action in ("open(hq + '/System/Handoffs/n.md','a').write('new request')", "os.remove(hq + '/System/Handoffs/n.md')"):
            r = self.go("claude", meanwhile=action)
            self.assertEqual(r.returncode, 1)
            self.assertIn("still open", r.stdout)
            self.assertNotIn("stop here", r.stdout)
    def test_no_copy_of_the_vault_is_kept(self): self.go(); self.assertFalse(os.path.exists(self.d + "/state/last-copy"))
    def test_a_date_change_alone_isnt_an_edit(self): self.go(meanwhile="os.utime(hq + '/Life/a.md', (1, 1))"); self.assertIn("by anyone: none", self.get("System/Handoffs/n.md"))
class Proof(Base):
    def test_a_failed_round_never_claims_a_read(self): self.go("claude", meanwhile="sys.exit(1)"); t = self.get("System/Handoffs/n.md"); self.assertIn("nothing here counts as checked", t); self.assertNotIn("code read", t)
    def test_claude_from_inside_codexs_sandbox_says_why(self): r = self.go("claude", CODEX_SANDBOX="seatbelt"); self.assertEqual(r.returncode, 1); self.assertIn("doesn't need to sign in", r.stdout); self.assertIn("still open", r.stdout); self.assertNotIn("# Round", self.get("System/Handoffs/n.md"))
    def test_a_failing_command_is_shown_whole(self): self.go(do="long"); self.assertIn("python3 test_x.py --last", self.get("System/Handoffs/n.md"))
    def test_says_what_really_ran(self): self.go(do="ran"); self.assertIn("Commands recorded by Codex: `python3 test_x.py` (ended with code 1)", self.get("System/Handoffs/n.md"))
    def test_every_command_is_listed_not_only_ones_it_knows(self):
        import runpy; proof = runpy.run_path(H)["proof"] if "H" in globals() else runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "handoff.py"))["proof"]
        log = lambda *c: "\n".join(json.dumps({"type": "item.completed", "item": {"type": "command_execution", "command": x, "exit_code": n}}) for n, x in enumerate(c))
        s = proof("codex", log("cat python.md", "go test ./...", "cargo test", "./run-tests.sh"))
        for c in ("`cat python.md` (ended fine)", "`go test ./...` (ended with code 1)", "`cargo test` (ended with code 2)", "`./run-tests.sh` (ended with code 3)"): self.assertIn(c, s)
        self.assertIn("isn't a test", s); self.assertNotIn("really ran", s); self.assertIn("and 5 more", proof("codex", log(*["cat %d" % i for i in range(45)])))
        self.assertIn("No commands", proof("codex", json.dumps({"type": "turn.completed"}))); self.assertIn("CHECK THIS", proof("codex", "junk"))
    def test_a_claim_with_nothing_run_is_a_code_read(self): self.go(do="claims"); self.assertIn("No commands were recorded, so this was a code read", self.get("System/Handoffs/n.md"))
    def test_no_log_isnt_the_same_as_nothing_ran(self): self.go(do="mute"); self.assertIn("couldn't tell which commands ran", self.get("System/Handoffs/n.md"))
    def test_claude_is_always_a_code_read(self): self.go("claude"); self.assertIn("this was a code read", self.get("System/Handoffs/n.md"))
    def test_no_python_is_said(self): self.go(do="nopython"); self.assertIn("Python wouldn't start", self.get("System/Handoffs/n.md"))
class Version(Base):
    def test_the_same_clean_version_isnt_checked_twice(self):
        self.go(); self.assertIn("Version checked: ", self.get("System/Handoffs/n.md")); r = self.go(); self.assertEqual(r.returncode, 1); self.assertIn("already checked this exact version", r.stdout); self.assertEqual(self.get("System/Handoffs/n.md").count("# Round"), 1)
        self.assertEqual(self.go("codex", "--again").returncode, 0); self.assertEqual(self.go("claude").returncode, 0, "the other AI is a separate check")
    def test_manifest_cannot_point_outside_copy(self):
        c = self.copy(); f = os.path.join(os.path.dirname(c), "before.json")
        data = json.load(open(f)); data["files"]["../elsewhere"] = "link"
        with open(f, "w") as out: json.dump(data, out)
        r = self.go("codex", "--copy", c, reviewed=False)
        self.assertEqual(r.returncode, 1); self.assertIn("scratch.py made", r.stdout)
        self.assertFalse(os.path.exists(self.d + "/saw"))
    def test_a_changed_copy_gets_a_new_check(self):
        c = self.copy(); self.assertEqual(self.go("codex", "--copy", c).returncode, 0); self.assertEqual(self.go("codex", "--copy", c).returncode, 1); open(c + "/x.py", "w").write("2\n"); self.assertEqual(self.go("codex", "--copy", c).returncode, 0)
    def test_a_stale_answer_is_called_stale(self):
        c = self.copy(); r = self.go("codex", "--copy", c, meanwhile="open(%r, 'w').write('moved on')" % (self.d + "/app/x.py")); self.assertEqual(r.returncode, 1); self.assertIn("STALE", self.get("System/Handoffs/n.md")); self.assertIn("Freeze it again", r.stdout); self.assertFalse(os.path.exists(self.d + "/state/clean.json"), "never remembered as clean")
    def test_frozen_notes_go_to_both_with_the_same_code(self):
        r = subprocess.run([sys.executable, "-B", self.hq + "/.agents/review/scratch.py", "notes", "Life/a.md"], capture_output=True, text=True); c = r.stdout.splitlines()[0]; self.assertEqual(r.returncode, 0, r.stdout)
        if moved(): self.skipTest(WHY)
        for to in ("codex", "claude"): self.assertEqual(self.go(to, "--copy", c).returncode, 0)
        import re; codes = re.findall(r"Version checked: (\w+), in", self.get("System/Handoffs/n.md")); self.assertEqual((len(codes), set(codes)), (2, {r.stdout.splitlines()[1][6:]}), "the same code scratch.py gave"); self.assertNotIn("STALE", self.get("System/Handoffs/n.md"))
    def test_a_changed_question_gets_a_new_check(self): self.go(); self.put("System/Handoffs/n.md", self.get("System/Handoffs/n.md").replace("# Decisions\n\nx", "# Decisions\n\ny")); self.assertEqual(self.go().returncode, 0)
    def test_an_unclean_version_can_go_again(self): self.go(FAKE_SAID="Against what [Owner] asked for: no.\nFIX NOW | A | b\nMust fix: A"); self.assertEqual(self.go().returncode, 0)
class Order(Base):
    def test_the_fresh_reviewer_goes_first(self): r = self.go("codex", "--copy", self.copy(), reviewed=False); self.assertEqual(r.returncode, 1); self.assertIn("which version the fresh reviewer checked", r.stdout); self.assertFalse(os.path.exists(self.d + "/saw"))
    def test_a_change_after_the_reviewer_is_caught(self):
        c = self.copy(); self.assertEqual(self.go("codex", "--copy", c).returncode, 0); os.remove(self.d + "/saw"); open(self.d + "/app/x.py", "w").write("2\n"); r = self.go("codex", "--copy", self.again(), reviewed=False); self.assertEqual(r.returncode, 1); self.assertIn("Something changed since", r.stdout); self.assertFalse(os.path.exists(self.d + "/saw"))
    def again(self): return os.path.realpath(subprocess.run([sys.executable, "-B", SCRATCH, "make", self.d + "/app"], capture_output=True, text=True).stdout.splitlines()[0])
    def test_no_reviewer_needs_a_reason(self):
        c = self.copy(); self.put("System/Handoffs/n.md", (NOTE % "x").replace("# What's done\n\n", "# What's done\n\nFresh reviewer checked: none, it wouldn't start\n")); self.assertEqual(self.go("codex", "--copy", c, reviewed=False).returncode, 0)
class Double(Base):
    def snap(self): return {os.path.join(d, f): open(os.path.join(d, f), "rb").read() for d, _, fs in os.walk(self.hq) for f in fs}
    def dc(self, brief, to="codex", *more, **k):
        return subprocess.run([sys.executable, "-B", self.hq + "/.agents/handoff/handoff.py", to, brief, "--double-check", *more], env={**self.env, "FAKE_MEANWHILE": "", "FAKE_DO": "", **k}, capture_output=True, text=True, cwd=self.d)
    def test_one_verdict_and_hq_is_untouched(self):
        open(self.d + "/brief.md", "w").write(NOTE % "x"); was = self.snap()
        for to in ("codex", "claude"):
            r = self.dc("brief.md", to); self.assertEqual(r.returncode, 0, r.stdout + r.stderr); self.assertIn("Must fix: none", r.stdout); self.assertIn("Nothing in HQ was written", r.stdout); self.assertIn("Version checked", r.stdout); self.assertIn("Check this properly for me", self.saw()["args"][-1])
        self.assertEqual(self.snap(), was); self.assertNotIn("Double check", str(os.listdir(self.d + "/state")))
    def test_double_check_matches_reviewer_version(self):
        copy = self.copy()
        code = subprocess.check_output([sys.executable, "-B", SCRATCH, "code", copy], text=True).strip()
        for version, result in [("deadbeef00", 1), ("", 1), (code, 0)]:
            t = (NOTE % "x").replace("# What's done\n\n", "# What's done\n\nFresh reviewer checked: %s\n" % version)
            open(self.d + "/brief.md", "w").write(t)
            r = self.dc("brief.md", "claude", "--copy", copy)
            self.assertEqual(r.returncode, result, r.stdout)
    def test_stale_double_check_brief(self):
        path = self.d + "/brief.md"
        for action in ("open(%r,'a').write('changed')" % path, "os.remove(%r)" % path):
            open(path, "w").write(NOTE % "x")
            r = self.dc("brief.md", "claude", FAKE_MEANWHILE=action)
            self.assertEqual(r.returncode, 1)
            self.assertIn("still open", r.stdout)
            self.assertIn("Must fix: none", r.stdout)
    def test_the_brief_cant_sit_in_hq(self): self.assertIn("outside HQ", self.dc(self.hq + "/System/Handoffs/n.md").stdout)
    def test_a_checker_that_isnt_there_stays_open(self):
        open(self.d + "/brief.md", "w").write(NOTE % "x"); r = self.dc("brief.md", HQ_HANDOFF_CODEX="/no/such/codex"); self.assertEqual(r.returncode, 1); self.assertIn("still open", r.stdout); r = self.go(HQ_HANDOFF_CODEX="/no/such/codex"); self.assertIn("still open", r.stdout); self.assertNotIn("# Round", self.get("System/Handoffs/n.md"))
    def test_a_checker_that_dies_stays_open(self): r = self.go(meanwhile="sys.exit(3)"); self.assertEqual(r.returncode, 1); self.assertIn("still open", r.stdout); self.assertEqual(self.go().returncode, 0, "it isn't remembered as clean")
class Start(Base):
    def test_a_lock_that_doesnt_hold_starts_nothing(self):
        for do, w in (("leaky", "isn't holding"), ("broken", "didn't answer")):
            r = self.go(do=do); self.assertEqual(r.returncode, 1); self.assertIn(w, r.stdout); self.assertFalse(os.path.exists(self.d + "/saw")); self.assertNotIn("# Round", self.get("System/Handoffs/n.md"))
    def test_only_a_scratch_copy(self):
        os.makedirs(self.d + "/review-fake/app");
        for p in (self.d, self.hq, os.path.expanduser("~"), self.d + "/review-fake/app", "/no/such"):
            r = self.go("codex", "--copy", p); self.assertEqual(r.returncode, 1, p); self.assertIn("--copy has to be", r.stdout); self.assertFalse(os.path.exists(self.d + "/saw"))
    def test_a_made_up_copy_is_refused(self):
        c = self.copy(); box = os.path.dirname(c); T = os.path.dirname(box); fake = self.d + "/review-x"; shutil.copytree(box, fake); bad = [fake + "/app"]
        def twin(change): b = tempfile.mkdtemp(prefix="review-", dir=T); shutil.rmtree(b); shutil.copytree(box, b); change(b); bad.append(b + "/app")
        twin(lambda b: open(b + "/before.json", "w").write("{}")); twin(lambda b: os.makedirs(b + "/more")); twin(lambda b: os.symlink("/etc", b + "/app/out")); twin(lambda b: os.makedirs(b + "/app/sub/Private")); twin(lambda b: open(b + "/before.json", "w").write(json.dumps({"root": "/x/Private/app", "files": {"x.py": "1"}})))
        for p in bad: r = self.go("claude", "--copy", p, reviewed=False); self.assertEqual(r.returncode, 1, p); self.assertIn("copy", r.stdout); self.assertFalse(os.path.exists(self.d + "/saw"), p)
    def test_only_a_finished_round_leaves_proof(self):
        f = self.d + "/state/done.jsonl"; self.go("codex", "--check"); self.go(meanwhile="sys.exit(3)"); self.go(do="broken"); self.assertFalse(os.path.exists(f)); c = self.copy(); self.go("codex", "--copy", c, meanwhile="open(%r, 'w').write('moved')" % (self.d + "/app/x.py")); self.assertFalse(os.path.exists(f), "stale"); self.go("codex", "--copy", self.copy()); self.assertEqual(json.loads(open(f).read())["root"], self.d + "/app")
    def test_the_copy_is_handed_over_both_ways(self):
        c = self.copy(); self.go("codex", "--copy", c); s = self.saw(); t = next(x for x in s["args"] if x.startswith("permissions.")); self.assertIn('"%s"="write"' % c, t); self.assertEqual(t.count('"write"'), 2); self.assertIn("--json", s["args"]); self.assertIn("/handoff-", s["tmp"])
        self.go("claude", "--copy", c); s = self.saw(); self.assertEqual(s["copy"], c); self.assertEqual(s["args"][s["args"].index("--add-dir") + 1], c); self.assertEqual(s["args"][s["args"].index("--tools") + 1], "Read,Grep,Glob")
    def test_a_copy_in_the_note_but_not_on_the_line(self): self.put("System/Handoffs/n.md", NOTE % ("`%s`" % self.copy())); self.assertIn("Add --copy", self.go().stdout)
    def test_never_starts_itself(self): self.assertIn("can't start another", self.go(HQ_HANDOFF="1").stdout)
class Hook(Base):
    def ask(self, tool, path, copy=None, **more):
        e = {**self.env, **({"HQ_HANDOFF_COPY": copy} if copy else {})}; k = "file_path" if tool in ("Read", "Edit", "Write") else "path"
        return subprocess.run([sys.executable, "-B", self.hq + "/.agents/handoff/closed.py"], input=json.dumps({"tool_name": tool, "tool_input": {k: path, **more}}), env=e, capture_output=True, text=True).returncode
    def test_reads_only(self): self.assertEqual([self.ask(t, "Life/a.md") for t in ("Read", "Edit", "Write", "Bash")], [0, 2, 2, 2])
    def test_the_copy_and_nothing_near_it(self):
        c = self.copy(); self.assertEqual((self.ask("Read", c + "/x.py", c), self.ask("Read", c + "/x.py"), self.ask("Read", c + "/../before.json", c), self.ask("Read", self.d + "/app/x.py", c), self.ask("Read", c + "x/y", c)), (0, 2, 2, 2, 2))
        os.symlink("/etc/hosts", c + "/link"); self.assertEqual(self.ask("Read", c + "/link", c), 2); self.assertEqual((self.ask("Glob", c, c, pattern="**/*.py"), self.ask("Glob", c, c, pattern="../*")), (0, 2))
    def test_closed_folders_stay_closed(self):
        for p in ("Private/x", ".git/config", "Life/__offlimits/x", "/etc/hosts"): self.assertEqual(self.ask("Read", p), 2, p)
@unittest.skipUnless(os.path.exists(REAL), "Codex isn't here")
class Locks(Base):
    def real(self, sh, copy=None):
        sys.dont_write_bytecode = True; import importlib.util; os.environ["HQ_HANDOFF_STATE"] = self.d + "/state"; s = importlib.util.spec_from_file_location("h", self.hq + "/.agents/handoff/handoff.py"); h = importlib.util.module_from_spec(s); s.loader.exec_module(h)
        h.CODEX = REAL; h.own_state(); box = self.d + "/handoff-box"; os.makedirs(box + "/tmp", exist_ok=True); e = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "CODEX", "ANTHROPIC", "OPENAI"))}; e.update(TMPDIR=box + "/tmp", CODEX_HOME=self.d + "/home"); os.makedirs(self.d + "/home", exist_ok=True)
        self.assertTrue(h.locked(e, copy, box), "locks hold and Python starts")
        return subprocess.run([REAL, "sandbox", "-P", "handoff", *h.codex_rules(None, copy, box), "--", "/bin/sh", "-c", sh], cwd=self.hq, env=e, capture_output=True, text=True, stdin=subprocess.DEVNULL).stdout
    def test_real_sandbox(self):
        c = self.copy(); os.makedirs(self.d + "/other"); os.makedirs(self.hq + "/Private"); self.put("Private/x", "SECRET"); probe = self.d + "/test-output"
        o = self.real('t(){ (echo x > "$1") 2>/dev/null && echo "wrote $2" || echo "shut $2"; }; t "%s/Life/a.md" note; t "%s/AGENTS.md" rules; t "%s/x" other; t "%s" tmp; t "%s/new.py" copy; cat "%s/Private/x" 2>/dev/null || echo "shut private"; cat "%s/Life/b.md"; cd "%s" && echo "print(6*7)" > t.py && /usr/bin/python3 t.py' % (self.hq, self.hq, self.d + "/other", probe, c, self.hq, self.hq, c), c)
        self.assertEqual(o.split("\n")[:-1], ["shut note", "shut rules", "shut other", "shut tmp", "wrote copy", "shut private", "two", "42"]); self.assertEqual(self.get("Life/a.md"), "one\n")
if __name__ == "__main__": unittest.main()

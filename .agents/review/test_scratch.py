"""Run: python3 .agents/review/test_scratch.py"""
import os, shutil, subprocess, sys, tempfile, unittest
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), "scratch.py")
def run(*a, cwd=None): return subprocess.run(a, cwd=cwd, capture_output=True, text=True)
def tool(*a): return run(sys.executable, S, *a)
def put(p, t):
    os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w").write(t)

class T(unittest.TestCase):
    def setUp(self):
        self.p = os.path.realpath(tempfile.mkdtemp()) + "/app"; p = self.p
        put(p + "/a.py", "one\n"); put(p + "/gone.py", "x\n"); put(p + "/built.txt", "old\n"); put(p + "/.gitignore", "secret/\n")
        run("git", "init", "-q", cwd=p); run("git", "add", "-A", cwd=p)
        run("git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "first", cwd=p)
        put(p + "/a.py", "one\ntwo unsaved\n"); put(p + "/new.py", "new\n"); os.remove(p + "/gone.py"); put(p + "/secret/money.json", "PRIVATE")
        os.symlink("/etc/hosts", p + "/outside"); r = tool("make", p); self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.out = r.stdout; self.c = r.stdout.splitlines()[0]
    def test_copy_is_the_work_as_it_is_now(self):
        self.assertIn("two unsaved", open(self.c + "/a.py").read()); self.assertTrue(os.path.exists(self.c + "/new.py")); self.assertFalse(os.path.exists(self.c + "/gone.py"))
    def test_private_ignored_files_stay_behind(self): self.assertFalse(os.path.exists(self.c + "/secret"))
    def test_outside_link_not_copied(self): self.assertFalse(os.path.lexists(self.c + "/outside")); self.assertIn("outside", self.out)
    def test_no_git_history(self): self.assertFalse(os.path.exists(self.c + "/.git")); self.assertEqual(sorted(os.listdir(os.path.dirname(self.c))), ["app", "before.json"])
    def test_an_old_secret_in_history_stays_behind(self):
        me = ("-c", "user.name=t", "-c", "user.email=t@t"); put(self.p + "/.env", "OLDSECRET"); run("git", "add", "-f", ".env", cwd=self.p); run("git", *me, "commit", "-qm", "oops", cwd=self.p); run("git", "rm", "-q", "--cached", ".env", cwd=self.p); run("git", *me, "commit", "-qm", "out", cwd=self.p)
        for args in ((self.p,),):
            r = tool("make", *args); self.assertEqual(r.returncode, 0, r.stdout); box = os.path.dirname(r.stdout.splitlines()[0]); self.assertNotIn("OLDSECRET", "".join(open(os.path.join(d, f), errors="ignore").read() for d, _, fs in os.walk(box) for f in fs))
    def test_a_folder_swapped_for_a_link_outside(self):
        put(self.p + "/data/report.txt", "mine"); run("git", "add", "-A", cwd=self.p); run("git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "d", cwd=self.p); shutil.rmtree(self.p + "/data"); o = tempfile.mkdtemp(); put(o + "/report.txt", "OUTSIDE"); os.symlink(o, self.p + "/data")
        c = tool("make", self.p).stdout.splitlines()[0]; self.assertFalse(os.path.lexists(c + "/data/report.txt")); self.assertFalse(os.path.lexists(c + "/data")); self.assertNotIn(__import__("hashlib").sha256(b"OUTSIDE").hexdigest(), open(os.path.dirname(c) + "/before.json").read(), "never even read")
    def test_ignore_rules_count_before_the_first_commit(self):
        d = os.path.realpath(tempfile.mkdtemp()); run("git", "init", "-q", cwd=d); put(d + "/.gitignore", "local-data/\n"); put(d + "/local-data/x", "SECRET"); put(d + "/a.py", "1"); r = tool("make", d); self.assertEqual(r.returncode, 0, r.stdout); c = r.stdout.splitlines()[0]; self.assertFalse(os.path.exists(c + "/local-data")); self.assertTrue(os.path.exists(c + "/a.py"))
    def test_writing_in_the_copy_leaves_the_real_one(self):
        put(self.c + "/built.txt", "regenerated\n"); r = tool("verify", self.c)
        self.assertEqual((r.returncode, open(self.p + "/built.txt").read()), (0, "old\n"), r.stdout)
    def test_catches_a_change_to_the_real_one(self):
        put(self.p + "/built.txt", "regenerated\n"); r = tool("verify", self.c); self.assertEqual(r.returncode, 3); self.assertIn("built.txt", r.stdout)
    def test_catches_a_commit(self):
        run("git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qam", "sneaky", cwd=self.p); self.assertEqual(tool("verify", self.c).returncode, 3)
    def test_no_link_of_any_kind_is_copied(self):
        real = self.p + "/built.txt"
        for n, to in (("full", real), ("near", "a.py"), ("up", "../" * 40 + real.lstrip("/")), ("broken", "nowhere")): os.symlink(to, self.p + "/" + n)
        r = tool("make", self.p); c = r.stdout.splitlines()[0]; self.assertFalse([f for d, ds, fs in os.walk(c) for f in ds + fs if os.path.islink(os.path.join(d, f))]); self.assertIn("up", r.stdout); self.assertEqual(open(real).read(), "old\n")
    def test_an_ignored_change_is_in_the_last_line(self):
        put(self.p + "/secret/money.json", "CHANGED BY A CHECK"); r = tool("verify", self.c); self.assertEqual(r.returncode, 0); self.assertIn("ignored", r.stdout.splitlines()[-1])
    def test_closed_folders_are_absent_from_copy_and_manifest(self):
        for name in ("Private", "nested/__offlimits"):
            put(self.p + "/" + name + "/blocked.txt", "SECRET")
        c = tool("make", self.p).stdout.splitlines()[0]
        self.assertNotIn("blocked.txt", open(os.path.dirname(c) + "/before.json").read())
        self.assertFalse(os.path.exists(c + "/Private"))
        self.assertFalse(os.path.exists(c + "/nested/__offlimits"))
    def test_common_secret_files_never_come_along(self):
        for n in (".env", ".env.local", "deep/.env", "id_rsa", "server.pem", "credentials.json"): put(self.p + "/" + n, "SECRET")
        put(self.p + "/env.py", "fine"); run("git", "add", "-f", ".env", cwd=self.p); c = tool("make", self.p).stdout.splitlines()[0]; self.assertTrue(os.path.exists(c + "/env.py"))
        for n in (".env", ".env.local", "deep/.env", "id_rsa", "server.pem", "credentials.json"): self.assertFalse(os.path.exists(c + "/" + n), n)
    def test_a_folder_with_no_git_or_no_commit_still_works(self):
        for start in (False, True):
            d = os.path.realpath(tempfile.mkdtemp()) + "/plain"; put(d + "/a.py", "one"); put(d + "/sub/b.py", "two"); put(d + "/.env", "SECRET"); put(d + "/node_modules/x.js", "x"); os.symlink("/etc/hosts", d + "/out")
            if start: run("git", "init", "-q", cwd=d)
            r = tool("make", d); self.assertEqual(r.returncode, 0, r.stdout + r.stderr); c = r.stdout.splitlines()[0]; self.assertEqual(sorted(f for _, _, fs in os.walk(c) for f in fs), ["a.py", "b.py"])
            put(c + "/a.py", "changed"); self.assertEqual(tool("verify", c).returncode, 0); put(d + "/a.py", "changed"); self.assertEqual(tool("verify", c).returncode, 3)
    def test_ignore_rules_count_with_no_git_at_all(self):
        d = os.path.realpath(tempfile.mkdtemp()) + "/plain"; put(d + "/.gitignore", "local-data/\n*.log\n"); put(d + "/local-data/notes.txt", "SECRET"); put(d + "/sub/x.log", "SECRET"); put(d + "/sub/.gitignore", "own.txt\n"); put(d + "/sub/own.txt", "SECRET"); put(d + "/a.py", "1")
        r = tool("make", d); self.assertEqual(r.returncode, 0, r.stdout); c = r.stdout.splitlines()[0]; self.assertEqual(sorted(f for _, _, fs in os.walk(c) for f in fs), [".gitignore", ".gitignore", "a.py"]); self.assertFalse(os.path.exists(d + "/.git")); put(d + "/a.py", "2"); self.assertEqual(tool("verify", c).returncode, 3)
    def test_a_diff_added_later_keeps_the_code(self):
        go = lambda: tool("code", self.c).stdout.strip(); was = go(); self.assertRegex(was, r"^\w{10}$"); put(self.c + "/change.diff", "x"); put(self.c + "/pictures/a.png", "x"); self.assertEqual(go(), was); put(self.c + "/a.py", "changed"); self.assertNotEqual(go(), was)
    def test_frozen_notes(self):
        v = os.path.realpath(tempfile.mkdtemp()); put(v + "/System/Plans/a plan.md", "v1"); put(v + "/Private/x.md", "SECRET"); e = {**os.environ, "HQ_VAULT": v}; go = lambda *a: subprocess.run([sys.executable, S, *a], capture_output=True, text=True, env=e)
        r = go("notes", "System/Plans/a plan.md"); self.assertEqual(r.returncode, 0, r.stdout); c = r.stdout.splitlines()[0]; two = go("notes", "System/Plans/a plan.md").stdout.splitlines(); self.assertNotEqual(two[0], c); self.assertEqual(two[1], r.stdout.splitlines()[1], "a second copy has the same code"); self.assertEqual("code: " + go("code", c).stdout.strip(), two[1]); self.assertEqual(open(c + "/System/Plans/a plan.md").read(), "v1"); self.assertEqual(go("verify", c).returncode, 0)
        put(v + "/System/Plans/a plan.md", "v2"); r = go("verify", c); self.assertEqual(r.returncode, 3); self.assertIn("a plan.md", r.stdout); self.assertEqual(open(c + "/System/Plans/a plan.md").read(), "v1")
        for bad in ("Private/x.md", "../x.md", "/etc/hosts", "System/none.md"): self.assertEqual(go("notes", bad).returncode, 1, bad)
    def test_never_copies_the_vault(self):
        d = tempfile.mkdtemp(); put(d + "/.claude/skills/cq-mode/SKILL.md", "x"); put(d + "/Private/x.md", "SECRET"); r = tool("make", d); self.assertEqual(r.returncode, 1); self.assertIn("vault", r.stdout)
    def test_refuses_a_folder_that_isnt_there(self): self.assertEqual(tool("make", "/no/such/folder").returncode, 1)
unittest.main()

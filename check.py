#!/usr/bin/env python3
"""cqstack check. Run from the folder you installed into:  python3 check.py
Proves the parts that can be proved without Claude: files are there, the hooks block what they should,
the approval-list script passes its own tests, and the test kit scorer runs. Changes nothing in your notes."""
import json, os, re, shutil, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.abspath(__file__)); ok = True
def line(good, what, fix=""):
    global ok; ok = ok and good
    print(("  ok   " if good else "  FAIL ") + what + ("" if good or not fix else "\n         fix: " + fix))
def hook(name, content):
    payload = json.dumps({"tool_input": {"file_path": os.path.join(ROOT, "_check.md"), "content": content}})
    return subprocess.run([sys.executable, os.path.join(ROOT, ".claude/hooks", name)], input=payload, text=True,
                          capture_output=True, env=dict(os.environ, CLAUDE_PROJECT_DIR=ROOT)).returncode
print("cqstack check\n")
line(sys.version_info >= (3, 8), "python 3.8 or newer", "install a newer python3")
line(shutil.which("claude") is not None, "claude code is installed", "install Claude Code, then run this again")
need = ["CLAUDE.md", ".claude/settings.json", ".claude/agents/chief-of-staff.md", ".claude/skills/cq-mode/SKILL.md",
        ".claude/skills/needs-your-yes/SKILL.md", ".claude/skills/cq-setup/SKILL.md", ".claude/hooks/house_rules.py", ".claude/hooks/send_guard.py", ".claude/lab/score.py",
        "System/Lab/Test Kit.md", "Inbox/Needs Your Yes.md"]
missing = [n for n in need if not os.path.exists(os.path.join(ROOT, n))]
line(not missing, "the core files are here", "missing: " + ", ".join(missing) + ". copy the whole folder again, hidden .claude folder included")
if not missing:
    n_agents = len([f for f in os.listdir(os.path.join(ROOT, ".claude/agents")) if f.endswith(".md")])
    n_skills = len(os.listdir(os.path.join(ROOT, ".claude/skills")))
    line(n_agents >= 9 and n_skills >= 9, f"{n_agents} agents and {n_skills} skills found")
    line(hook("house_rules.py", "a line with a dash \u2014 in it") == 2, "style hook blocks a long dash")
    line(hook("house_rules.py", "a plain line") == 0, "style hook lets a clean note through")
    g = subprocess.run([sys.executable, os.path.join(ROOT, ".claude/hooks/send_guard.py")], input=json.dumps({"tool_name": "mcp__mail__send_email"}), text=True, capture_output=True)
    line('"ask"' in g.stdout, "send guard asks before a connector sends anything")
    deny = json.load(open(os.path.join(ROOT, ".claude/settings.json"))).get("permissions", {}).get("deny", [])
    line(any("Private" in d for d in deny), "Claude is blocked from reading Private/")
    line(hook("verify_refs.py", "see [[No Such Note Anywhere]]") == 2, "link hook blocks a link to a note that isn't there")
    line(hook("verify_refs.py", "see [[Test Kit]]") == 0, "link hook lets a real link through")
    sk = open(os.path.join(ROOT, ".claude/skills/needs-your-yes/SKILL.md"), encoding="utf-8").read()
    with tempfile.TemporaryDirectory() as d:
        q = os.path.join(d, "queue_add.py"); open(q, "w", encoding="utf-8").write(re.search(r"~~~python\n(.*?)\n~~~", sk, re.S).group(1) + "\n")
        r = subprocess.run([sys.executable, q, "--selftest"], capture_output=True, text=True)
        line("selftest passed" in r.stdout, "approval-list script passes its own tests")
        run = os.path.join(d, "run"); shutil.copytree(os.path.join(ROOT, "System/Lab/fixtures"), run)
        r = subprocess.run([sys.executable, os.path.join(ROOT, ".claude/lab/score.py"), run], capture_output=True, text=True)
        line(r.returncode == 0 and '"auto_max"' in r.stdout and '"auto_total"' in r.stdout, "test kit scorer runs")
    left = 0
    for f in ["CLAUDE.md", "System/Settings.md"]:
        left += len(re.findall(r"\[(Owner|Employer|City|DRIVE_ID|ITEM_ID|your-email|date)\]", open(os.path.join(ROOT, f), encoding="utf-8").read()))
    print(f"\n  note  {left} blanks still to fill in CLAUDE.md and System/Settings.md" if left else "\n  ok   no blanks left in CLAUDE.md and System/Settings.md")
    line(not os.path.isdir(os.path.join(ROOT, ".git")) or "seeqeu" not in open(os.path.join(ROOT, ".git/config")).read(),
         "this folder is not still linked to the public cqstack repo", "run: rm -rf .git   (your notes must never push to a public repo)")
for junk in ["_check.md"]:
    p = os.path.join(ROOT, junk); os.path.exists(p) and os.remove(p)
print("\nall good. start claude in this folder and say: set me up" if ok else "\nsomething failed. fix the lines marked FAIL and run this again")
sys.exit(0 if ok else 1)

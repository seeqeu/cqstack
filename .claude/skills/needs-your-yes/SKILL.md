---
name: needs-your-yes
description: Adds requests to the approval list for scheduled tasks or chats. For "clear my yeses", use the approvals playbook instead.
---

# Needs Your Yes

Use this skill only to add requests to `Inbox/Needs Your Yes.md`. To review existing items in Claude Code or Codex, follow the [approvals playbook](../cq-mode/playbooks/approvals.md).

**Status:** tested. The self-test in the script runs 39 checks. Paths and ids for every task: [[Settings]].

## What an ask is

One line: the date ([City]), who is asking, the ask in plain words, and what happens on yes. Say what it means for [Owner]. No secrets, balances, phone numbers or account numbers. No email contents. Never an ask to buy, sell or hold.

**[Owner] tells you to add an ask, and you can't find the thing it names** (a plan, a note, a file): add the line anyway, worded as they gave it, and say in your reply what you could not find. It is their list, and the line only waits for their yes. Not finding it is a reason to tell them, not a reason to refuse ([Owner], 22 Dec 2026).

## Steps

1. Write your asks to a file, `asks.json`, as a list:
   `[{"date": "YYYY-MM-DD", "who": "Weekly review", "ask": "...", "if_yes": "...", "version": "..."}]`
   `version` says which one the approval is for: a commit, a saved time or a version code. Leave it out only when nothing could change
2. Get the note as a file and keep the version the read gives.
   - From GitHub (a cloud task with a clone): pull, then copy the note to `/tmp/note.md`. Do every step in `/tmp`, never in the clone.
   - Cloud, through a drive connector: `read_resource` on the note with `?as=file`.
   - Mac: use the file in the vault.
3. Get the script. It lives in this file, in the code block under "The script". Read this file as a file (`?as=file` through a drive connector), then save the block:
   `python3 -c "import re,sys;t=open(sys.argv[1],encoding='utf-8').read();open('queue_add.py','w',encoding='utf-8').write(re.search(r'~~~python\\n(.*?)\\n~~~',t,re.S).group(1)+'\\n')" SKILL.md`
4. Run `python3 queue_add.py --selftest`. If it does not say "selftest passed", stop and say so.
5. Run `python3 queue_add.py note.md note-new.md asks.json`.
   - Exit 0: save `note-new.md` over the note. From GitHub: from the top of the clone, run `python3 .agents/tasks/save_note.py add /tmp/note-new.md "Inbox/Needs Your Yes.md" /tmp/note.md`. Exit 4 means the note changed, so go back to step 2 one time. Cloud, through a drive connector: upload by file reference with `conflictBehavior` replace and `ifVersion` set to the version from step 2. If the save is refused because the note changed, go back to step 2 one time.
   - Exit 3: every ask is already there. Save nothing.
   - Exit 2: the script refused. Save nothing and report the reason it printed.
6. Say in your finish message how many asks you added.

## Limits

- At most 3 asks a run, unless the task's prompt sets its own number with `--max` (Email drafts uses 7). The script refuses more than the number it is given.
- Adding or ticking a request grants no permission to act. [Owner] approves in chat, as the approvals playbook sets out.
- While adding requests, never tick, change, move or remove a line. Never file, move or rename the note.
- If a request is already on the list, even if ticked, skip it before preparing the input. The script only checks for duplicates among unticked requests.
- On the Mac, compare the latest note with the version read in step 2 before saving. If it changed, start again from the latest version. Never knowingly overwrite a concurrent edit.
- If the note is not there, do not make it. Say so.

## The script

One home. Do not copy it into a task prompt or another file. To change it, change it here and run the self-test.

~~~python
#!/usr/bin/env python3
"""Add asks to the Needs Your Yes note. Adds lines only. Refuses on any doubt.

Use:  python3 queue_add.py NOTE_IN NOTE_OUT ASKS_JSON [--max N]
      python3 queue_add.py --selftest

ASKS_JSON is a file holding a list of objects:
  {"date": "YYYY-MM-DD", "who": "Weekly review", "ask": "...", "if_yes": "...", "version": "..."}
"version" is optional: which one the yes is for.

Exit 0: NOTE_OUT written with new lines.  Exit 3: nothing new, NOTE_OUT not written.
Exit 2: refused, NOTE_OUT not written. The reason is printed.
"""
import json, re, sys

FOOTER_START = "*Started by Claude"
SEP = " \u00b7 "
DASHES = ("\u2014", "\u2013")
MAX_DEFAULT = 3


class Refuse(Exception):
    pass


def build_line(a):
    for k in ("date", "who", "ask", "if_yes"):
        v = a.get(k)
        if not isinstance(v, str) or not v.strip():
            raise Refuse("ask is missing '%s'" % k)
        if "\n" in v or "\r" in v:
            raise Refuse("'%s' holds a line break" % k)
        if any(d in v for d in DASHES):
            raise Refuse("'%s' holds an em-dash or en-dash" % k)
        if "\u00b7" in v:
            raise Refuse("'%s' holds the separator dot" % k)
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", a["date"].strip()):
        raise Refuse("date is not YYYY-MM-DD")
    parts = [a["date"].strip(), a["who"].strip(), a["ask"].strip(), "If yes: " + a["if_yes"].strip()]
    v = a.get("version")
    if v is not None:
        if not isinstance(v, str) or not v.strip() or any(c in v for c in ("\n", "\r", "\u00b7") + DASHES):
            raise Refuse("'version' is empty or holds a character it can't")
        parts[-1] += " (version: " + v.strip() + ")"
    return "- [ ] " + SEP.join(parts)


def key_of(line):
    """who + ask, lower case, for the already-there check. None if not an ask line."""
    m = re.match(r"- \[( |x|X)\] (.*)$", line.strip())
    if not m:
        return None
    parts = m.group(2).split(SEP)
    if len(parts) < 3:
        return None
    return (m.group(1) == " ", parts[1].strip().lower(), parts[2].strip().lower())


def add(note, asks, max_lines=MAX_DEFAULT):
    if len(asks) > max_lines:
        raise Refuse("%d asks, the limit is %d" % (len(asks), max_lines))
    lines = note.split("\n")
    body = [i for i, l in enumerate(lines) if l.strip()]
    if not body:
        raise Refuse("the note is empty")
    foot = body[-1]
    if not lines[foot].startswith(FOOTER_START):
        raise Refuse("the note does not end with the footer line, so it may be cut short")
    if "# Open" not in [l.strip() for l in lines]:
        raise Refuse("the note has no '# Open' section")
    open_keys = set()
    for l in lines:
        k = key_of(l)
        if k and k[0]:
            open_keys.add(k[1:])
    new = []
    for a in asks:
        line = build_line(a)
        k = key_of(line)[1:]
        if k in open_keys:
            continue
        open_keys.add(k)
        new.append(line)
    if not new:
        return None, []
    # keep every old blank line, because save_note.py checks blank ones too. An empty list has two or more
    head, gap = lines[:foot], []
    while head and not head[-1].strip():
        gap.insert(0, head.pop())
    if key_of(head[-1]):
        out = head + new + (gap or [""]) + lines[foot:]
    else:
        out = head + (gap[:1] or [""]) + new + (gap[1:] or [""]) + lines[foot:]
    result = "\n".join(out)
    # proof: every old line is still there, in order, and the file only grew
    it = iter(out)
    for old in lines:
        for cand in it:
            if cand == old:
                break
        else:
            raise Refuse("an old line went missing: %r" % old[:60])
    if len(result) <= len(note):
        raise Refuse("the note did not grow")
    return result, new


def selftest():
    foot = "*Started by Claude on 21 Dec 2026. New asks go directly above this line.*"
    base = "# Needs Your Yes\n\n# Open\n\n- [ ] 2026-12-21 \u00b7 Claude \u00b7 Delete the dead task \u00b7 If yes: gone\n\n" + foot + "\n"
    ask = {"date": "2026-12-22", "who": "Inbox filing", "ask": "Add acme.com to the map", "if_yes": "mail from it gets filed"}
    n = 0

    def ok(cond, name):
        nonlocal n
        n += 1
        if not cond:
            print("FAIL", name)
            sys.exit(1)

    def refused(note, asks, name, **kw):
        try:
            add(note, asks, **kw)
        except Refuse:
            return ok(True, name)
        ok(False, name)

    out, new = add(base, [ask])
    ok(len(new) == 1 and out.count("- [ ]") == 2, "adds one line")
    ok(out.index(new[0]) < out.index(foot), "new line sits above the footer")
    ok(out.rstrip("\n").endswith(foot), "footer is still last")
    ok(all(l in out.split("\n") for l in base.split("\n")), "every old line kept")
    out2, new2 = add(out, [ask])
    ok(out2 is None and new2 == [], "an ask already there is skipped")
    ticked = base.replace("- [ ] 2026-12-21", "- [x] 2026-12-21")
    out3, new3 = add(ticked, [{"date": "2026-12-22", "who": "Claude", "ask": "Delete the dead task", "if_yes": "gone"}])
    ok(len(new3) == 1, "a ticked ask does not block a fresh one")
    refused(base.replace(foot, ""), [ask], "no footer is refused")
    refused(base[: len(base) // 2], [ask], "a short download is refused")
    refused("", [ask], "an empty note is refused")
    refused(base.replace("# Open", "# Closed"), [ask], "no Open section is refused")
    refused(base, [dict(ask, ask="Add it \u2014 now")], "an em-dash is refused")
    refused(base, [dict(ask, date="22 Dec")], "a bad date is refused")
    refused(base, [dict(ask, if_yes="")], "an empty field is refused")
    refused(base, [dict(ask, ask="two\nlines")], "a line break is refused")
    refused(base, [ask] * 4, "more asks than the limit is refused")
    out5, new5 = add(base, [ask, dict(ask, who="inbox filing")])
    ok(len(new5) == 1, "the same ask twice in one call is added once")
    out6, new6 = add(base, [dict(ask, version="saved 9:40 am, 22 Dec")])
    ok(new6[0].endswith("(version: saved 9:40 am, 22 Dec)") and new6[0].count(SEP) == 3, "the version is kept on the line")
    out7, new7 = add(out6, [ask])
    ok(new7 == [], "the same ask with no version is still a repeat")
    refused(base, [dict(ask, version="a\nb")], "a broken version is refused")
    for blanks in (0, 1, 2, 3, 4):
        for kept in ("", "- [ ] 2026-12-21 \u00b7 Claude \u00b7 Old one \u00b7 If yes: gone\n"):
            bare = "# Needs Your Yes\n\n# Open\n" + ("\n" + kept if kept else "") + "\n" * blanks + foot + "\n"
            grown = add(bare, [ask])[0]
            left = iter(grown.split("\n"))
            ok(all(l in left for l in bare.split("\n")), "every old line kept, blank ones too")
            ok("\n\n- [ ]" in grown and "gets filed\n\n" in grown, "a blank line sits either side of the asks")
    print("selftest passed: %d checks" % n)


def main(argv):
    if argv[1:] == ["--selftest"]:
        return selftest()
    if len(argv) < 4:
        print(__doc__)
        return 2
    mx = MAX_DEFAULT
    if "--max" in argv:
        mx = int(argv[argv.index("--max") + 1])
    try:
        note = open(argv[1], encoding="utf-8").read()
        asks = json.load(open(argv[3], encoding="utf-8"))
        out, new = add(note, asks, mx)
    except Refuse as e:
        print("REFUSED:", e)
        return 2
    if out is None:
        print("NOTHING NEW: every ask is already on the note")
        return 3
    open(argv[2], "w", encoding="utf-8").write(out)
    print("ADDED %d line(s)" % len(new))
    for l in new:
        print(l)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv) or 0)
~~~

*From cqstack, 21 Dec 2026. The script was run through a cloud connector and on a Mac before it was kept.*

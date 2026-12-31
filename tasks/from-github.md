Paste everything under the line above the first line of a task prompt. It changes where the task reads and saves your notes, and nothing else. Set the repo up first with [the notes guide](../docs/notes-everywhere.md).

---

HQ COMES FROM GITHUB
This section only changes where HQ is read and saved. On that, it beats any line below. It never adds to what this task may write, move, send or delete.

1. Start. Work in the cloud container, never on [Owner]'s computer. Use the clone of the private HQ repo that this task was given. If there isn't one, attach the repo and clone it. Work on main. If the clone is shallow, run git fetch --unshallow.
2. Paths. Every HQ path below means the same file in that clone, so HQ/System/Settings.md is System/Settings.md at the top of it. Where this prompt says [Settings: X], use the "HQ in GitHub" table in System/Settings.md. Where it says to read HQ through a drive connector, read it from the clone instead. If a line below says to stop when the drive connector is missing, that only counts for files outside HQ. Where it says to skip git or to search the drive for what changed, use git log in the clone.
3. Nothing changes for mail, or for files outside HQ. Reach those the way the lines below say.
4. Never edit, add or delete anything in the clone yourself, and never run git commit, push, stash or reset there. Build every note in /tmp. All saving goes through .agents/tasks/save_note.py, run from the top of the clone. Give any subagent this whole section too.
   - A new note: python3 .agents/tasks/save_note.py new /tmp/draft.md "System/Findings/name.md". If the name is taken it adds -2 itself. Use the name it prints.
   - Lines added to an older note: copy it from the clone to /tmp/base.md, make /tmp/draft.md from that with your lines added, then python3 .agents/tasks/save_note.py add /tmp/draft.md "System/Findings/upgrades.md" /tmp/base.md
   - An Inbox note to file, only if this prompt allows it: copy it to /tmp/base.md and read that copy, then python3 .agents/tasks/save_note.py move "Inbox/name.md" "Projects/name.md" /tmp/base.md. The folder has to exist already. 10 in any 12 hours at most, across every task.
   - The document map, only if this prompt or its skill refreshes it: python3 .agents/tasks/save_note.py map /tmp/draft.md /tmp/base.md. It's the one note where old lines may change.
5. Read what it prints.
   - Exit 0: saved.
   - Exit 4: the note changed on GitHub. Copy it again, add your lines to that fresh copy, and run it once more. For the map, work out your changes again from the fresh copy and never reuse the old draft. For a move, copy and read the note again first and make sure it still belongs there.
   - Exit 6: GitHub went quiet and it may have saved. Keep the draft, wait a few minutes, clone again into a new folder and run the same command there once. For a move, look at both places first.
   - Anything else: not saved. Don't work around it. Say what it printed in the finish message.
   - A refused line can be fixed: reword a dash, take out a possible secret, and never print the secret anywhere. Try twice at most.
6. Hooks may not run here. Check your own lines for em-dashes, passwords, tokens and account numbers before you save. That goes for asks on the approval list as well.
7. Never delete or rename a file in HQ, and don't fix links in older notes or commit, even where a skill says to. File Inbox notes only with move, as in 4. Leave [Owner] a short list of the rest: anything past the 10, notes that need a new name or folder, files that aren't notes, and links a move broke. A note that turns out to hold a secret stays where it is, because Private/ isn't in this clone. Give [Owner] its file name only.
8. The approval list comes last. Pull, then follow the needs-your-yes skill's GitHub steps. If the save gives exit 4, do it once more from the top.
9. If the repo can't be opened, try once more. If it still fails, save nothing in HQ, do only the parts that need no HQ file, and say so first in the finish message.
10. If a note didn't save, or may not have, give its name, what it was about in one line, and what the script printed. Never put its text in the finish message, because the secret check can miss things.

---
name: weekly-review
description: Sunday weekly review of HQ: what changed, stale notes, open loops, backups. Use when asked for a weekly review or on the Sunday schedule.
---

# Weekly review

Run with the chief-of-staff. Write the result to System/Findings/YYYY-MM-DD-weekly-review.md in house note format.

0. **Preflight:** check HQ and ~/Developer/hq.git are reachable and git can commit. If not, note it in the findings file, skip the commit and carry on read-only. Never wait on a prompt. If new commits landed in the last 10 minutes, [Owner] is working live: re-read before committing.
1. **What changed:** git log for the last 7 days (git history lives at ~/Developer/hq.git, work tree is HQ).
2. **Inbox:** librarian files everything in Inbox/; list what needs [Owner].
3. **Open loops:** to-dos or "next" items older than 30 days.
4. **Stale:** notes marked active or current that haven't changed in 90 days.
5. **Backups:** HQ in OneDrive (Apps/ObsidianOneDrive/HQ), git clean, free disk space above 20 GB.
6. **Chat sweep:** if the claude.ai chat tools are available, list the last week's chats and move any decision, quote, plan or deadline into HQ (log it in System/Chats Index.md). Skip personal and health chats unless [Owner] asks.
7. **Scout:** top 3 opportunities this week (the `opportunity-scan` skill).
8. **Upgrades:** say how many lines were added to System/Findings/upgrades.md this week. Don't pick or propose any: that's the Upgrade Lab's first step.
9. **Tidy (first Sunday of the month):** run `python3 .claude/tools/tidy.py .` and `python3 .claude/tools/links.py .` as a dry run. If either would change more than 20 notes, write the list for [Owner]; otherwise apply both and commit.
9b. **OneDrive Map (first Sunday of the month):** refresh System/OneDrive Map.md from the Microsoft 365 connection (folder sizes, new key documents, anything dumped at the root). Skip the off-limits folder entirely. If the connection isn't available, note it and move on.
10. **Upgrade Lab:** don't run it from here. It has its own timer, once a fortnight. Give the date of its last run from System/Lab/Scoreboard.md.
11. **Reviewer:** run the reviewer agent over the findings note, then run `.claude/hooks/house_rules.py` on every note written (hooks don't fire outside Claude Code).

Subagents run in the cloud and can't see the Mac: copy the files they need to them first and name every folder to check. Count notes, not attachments, toward the 20-file move limit. Judge staleness by dates in the notes, not git dates.
Finish with: 3 things for [Owner] to decide, max.

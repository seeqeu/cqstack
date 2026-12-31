# Timed jobs

A job that runs by itself, checks its own work, and can't change anything. Needs Claude Code, and your notes in git.

1. A plain script counts things first
2. Claude writes the report. It can only read, and hands the report back as text
3. A fresh Claude checks it. It gets two goes at fixing, with a new check each time
4. The script saves one new note. If the report didn't pass, you get a short notice and the draft stays in `state/failed`

**Try it once by hand:** `python3 .agents/jobs/run_job.py weekly-review`

**Then put it on a timer:**

1. In `jobs.json`, change `"when": null` to `"when": {"weekday": "sun", "time": "18:30", "from": "2027-01-03"}`. `from` is the first day it may run
2. Have something call `due.py` every 15 minutes. On a Mac or Linux, `crontab -e` and this line, with your own path:
   `*/15 * * * * /usr/bin/python3 /path/to/your/folder/.agents/jobs/due.py`

It runs once per slot, catches up if the computer was asleep, tries twice at most, and tells you on screen if it gives up. I run mine from a small Mac app, not cron, so cron is untested here. On a Mac, a timer may not be allowed to read a folder inside iCloud or OneDrive. A normal folder such as `~/HQ` avoids that. If yours has to stay in a cloud drive, keep this `jobs` folder somewhere else and set `hq` in `config.json` to your notes folder.

If your git history is kept somewhere the notes folder doesn't point to, set `HQ_GIT` to it. If something syncs your notes and keeps a log, put its path in `config.json` as `sync_log`.

`"when": null` means the timer never starts it. You can still run it by hand, or write its name in a file called `run-now` in this folder and the next `due.py` picks it up.

Set `"codex": true` on a job to have Codex check it as well.

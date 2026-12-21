# START HERE

**Type:** setup guide · **Time:** about an hour for the basics

## Contents
- [[#What you need]]
- [[#Set it up]]
- [[#Try it]]
- [[#Add the weekly jobs]]
- [[#Make it yours]]

# What you need

- A paid Claude plan with Claude Code on your computer.
- A folder for your notes. Obsidian is free and reads it well.
- Optional: a cloud drive (OneDrive, iCloud or Drive) so your phone sees the same notes.
- Optional: a private GitHub repo for history. Never a public one.

# Set it up

1. Copy this whole folder to where your notes will live. That folder is now your vault.
2. Search every file for square brackets and fill them in:
   - `[Owner]` → your first name.
   - `[Employer]` → where you work, or delete the line.
   - `[City]` → your city, for dates.
   - `[project]` → your own builds, or delete the line.
   - `[DRIVE_ID]`, `[ITEM_ID]`, `[your-email]`, `[github-user]` → only needed for the scheduled tasks.
3. Open `CLAUDE.md` and write the "Who this is for" and "How to talk to [Owner]" sections in your own words. This is the part that makes it yours.
4. Make a folder called `Private` in the vault. Secrets go there and nowhere else. It is in `.gitignore`.
5. Check the `model:` line in each file in `.claude/agents/`. The Coach and red-team-heavy are set to the strongest model the original owner had. Change them to one you have.
6. Start Claude Code from the vault folder. The agents, skills and hooks load on their own.

# Try it

Say these in Claude Code, one at a time:

1. "Read CLAUDE.md and tell me what you are not allowed to do."
2. "File the inbox." (Drop a note in `Inbox/` first.)
3. "Red team this plan: [something you are deciding]."
4. "Add an ask to my approval list: remind me to review the rulebook."

Then run the Test Kit once, so you have your own baseline:

1. "Read `System/Lab/Test Kit.md` and run every job once on the current crew. Score it with `.claude/lab/score.py`."
2. Look at `System/Lab/Scoreboard.md`.

# Add the weekly jobs

The prompts are in `tasks/`. Each one is a scheduled task you make in Claude.

1. Fill in `System/Settings.md` first. The tasks read their paths from it.
2. Start with one task: the weekly review. Run it by hand once and read what it wrote.
3. Add the others only after the first one has run clean twice.
4. Put mechanical tasks on the cheapest model (inbox filing on Haiku). Keep judgement on a bigger one.

# Make it yours

- **Your voice.** Fill in the blank block in `.claude/skills/voice/SKILL.md` with how you really text. Paste in 20 of your own messages and ask Claude to write the rules from them.
- **Your tests.** When the crew makes a real mistake, write it as a proposed test. A test built from a real mistake is worth ten imagined ones.
- **Your Lab.** Run the Upgrade Lab once a fortnight at most. It asks. It never merges on its own.
- **Your safety rules.** The Safety section of `CLAUDE.md` is the one part the Lab may never edit. Read it twice.

*Written for the HQ Kit on 21 Dec 2026.*

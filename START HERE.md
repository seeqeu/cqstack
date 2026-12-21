# START HERE

**Type:** setup guide · **Time:** about 15 minutes for the basics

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
2. Run `python3 check.py`. It proves the hooks and scripts work on your machine.
3. Start Claude Code from the vault folder and say yes when it asks to trust it. The agents, skills and hooks load on their own.
4. Say `set me up`. The `cq-setup` skill asks about ten questions and fills in the blanks in `CLAUDE.md`, your voice rules and `System/Settings.md`. Every question has a default. `examples/sam.md` shows a finished one.
5. Read the "Who this is for" and "How to talk" sections it wrote, and fix anything that isn't you. This is the part that makes it yours.
6. Make a folder called `Private` in the vault. Secrets go there and nowhere else. Claude is blocked from reading it, and it's in `.gitignore`.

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

*Written for cqstack on 21 Dec 2026.*

# START HERE

**Type:** setup guide · **Time:** about 15 minutes for the basics

## Contents
- [[#What you need]]
- [[#Set it up]]
- [[#Try it]]
- [[#Add the weekly jobs]]
- [[#Make it yours]]
- [[#Using another AI tool]]

# What you need

- A paid Claude plan with Claude Code on your computer. Got a different tool? Read [[#Using another AI tool]] first.
- A folder for your notes. Obsidian is free and reads it well.
- Optional: a cloud drive (OneDrive, iCloud or Drive) so your phone sees the same notes.
- Optional: a private GitHub repo for history. Never a public one.

# Set it up

1. Copy this whole folder to where your notes will live. That folder is now your vault.
2. Give it a backup. In the vault folder, run these one at a time:
   - `rm -rf .git`, only right after a fresh copy. It cuts the link to the public cqstack repo.
   - `git init`. If the vault is in a cloud drive, run `git init --separate-git-dir ~/my-hq.git` instead, so the history stays out of the cloud folder.
   - `git add -A`, then `git commit -m "First copy"`.
   - Optional: add a **private** remote and push to it. Never a public one: these are your notes.
3. Run `python3 check.py`. It proves the hooks and scripts work on your machine.
4. Start Claude Code from the vault folder and say yes when it asks to trust it. The agents, skills and hooks load on their own.
5. Say `set me up`. The `cq-setup` skill asks about ten questions and fills in the blanks in `AGENTS.md`, your voice rules and `System/Settings.md`. Every question has a default. `examples/sam.md` shows a finished one.
6. Read the "Who this is for" and "How to talk" sections it wrote, and fix anything that isn't you. This is the part that makes it yours.
7. Make a folder called `Private` in the vault. Secrets go there and nowhere else. The rulebook tells Claude never to open it, and it's in `.gitignore`.

# Try it

Say these in Claude Code, one at a time:

1. "Read AGENTS.md and tell me what you are not allowed to do."
2. "File the inbox." (Drop a note in `Inbox/` first.)
3. "Red team this plan: [something you are deciding]."
4. "Add an ask to my approval list: remind me to review the rulebook."

Then run the Test Kit, so you have your own baseline:

1. "Read `System/Lab/Test Kit.md` and run every job 3 times on the current crew, following its 'How a run works'. Score each run with `.claude/lab/score.py`."
   - Cost: 57 job runs cost about US$7.60 on 22 Dec 2026, when the kit had 19 jobs. It has 22 now, so expect more.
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
- **Your safety rules.** The Safety section of `AGENTS.md` is the one part the Lab may never edit. Read it twice.

# Using another AI tool

Tested so far: Claude Code, and Cursor's command line agent. Codex is tested as a second checker that Claude hands work to, not as the main tool.

- **Carries over by itself:** the rulebook, the skills and the role files. They are plain text. The rulebook is `AGENTS.md`, a name many AI tools look for. `CLAUDE.md` is two lines that point Claude Code at it. In the Cursor test every role ran on one model, so the model named in each role file did nothing.
- **Needs its own adapter:** the guards. The main one is the send guard, which stops a connected app from sending, inviting, moving, deleting or buying without your yes. It looks for words like those in the action's name and inside the request, so it can still miss one that's worded oddly. Claude Code and Cursor are covered. No other tool is yet, so don't connect your mail or calendar to one.
- **Cursor says no, not "are you sure?".** The guard refuses the action outright. Keep `"failClosed": true` in `.cursor/hooks.json`: without it, a crashed guard let a send through in our test.
- **Also on Cursor:** the hooks for long dashes, dead links and past lessons run through `.cursor/hooks/adapter.py`, tested with a real run. The one that saves your corrections is wired up there but not tested.
- **Not guarded on any tool:** shell commands and browser clicks. The send guard only sees connected apps.

- **Handing work to Codex:** install the Codex app or command line tool and sign in, then say "get Codex on this". It's found by itself in the usual places. If not, set `HQ_HANDOFF_CODEX` to its full path. It works on a Mac or Linux.

*Written for cqstack on 21 Dec 2026. Other tools added 22 Dec 2026, Codex 24 Dec 2026.*

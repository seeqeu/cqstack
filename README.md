# cqstack

Hey, i'm chris quevedo. My initials are cq, hence the name.

I'm a principal product designer in Sydney, Australia. Not an engineer.

I wanted an AI that knows my stuff, do the boring jobs while i'm out, and not make shit up. What i got at first was a pile of prompts. It forgot things. It guessed instead of checking.

So i stopped writing prompts and built a system instead.

- A rulebook.
- A small crew of agents, one job each.
- Playbooks, so each kind of job gets done my way.
- Scripts that block mistakes before they land.
- One list for everything that needs my yes.
- A lab for testing changes to the crew, so i can keep what scores better and not what sounds better.
- No tie to one AI. Same rules, whichever model is running.

The whole point is a better answer to whatever gets asked. Everything else is how it gets there: two agents that share one memory, learn from the same corrections and double check each other.

So cqstack is that system, with my life taken out. Not selling anything. Take it, gut it, make it yours.

[Set it up](START%20HERE.md) · [See what was tested](docs/review.md) · [Known limits](#known-limits)

## How it works

Agent 1 leads the job. It does the work, makes the fixes and gives one answer back. Agent 2 shares the same memory and gives a second check when the stakes are higher.

They're interchangeable. Start in the other one and the roles swap. The rules and lessons stay the same, but the two don't run every check the same way. [The setup guide](START%20HERE.md#what-works-in-each-tool) shows where they differ.

<picture>
  <source media="(max-width: 600px)" srcset="assets/system-mobile.svg">
  <img src="assets/system.svg" alt="A person sets the brief. Agent 1 leads, and agent 2 can swap roles with it. A fresh reviewer checks the work, then agent 2 if the stakes are higher. Work that needs fixing goes round again, and work that holds up goes back to the person. Corrections, upgrade notes and decisions go into shared memory, which feeds the next job. The optional Upgrade Lab tests rule changes" width="860">
</picture>

It's just a folder of Markdown and Python. No service, no database. Every rule, lesson, decision and score is a file that can be opened, changed and versioned.

## How it gets better

When something gets corrected, agent 1 fixes it and writes one short lesson: what went wrong, and what to do next time. Both agents read the newest six at the start of a session, so it shouldn't need saying twice. That's the idea anyway. It's still a reminder, so it can get missed, and older ones drop off.

<picture>
  <source media="(max-width: 600px)" srcset="assets/loop-mobile.svg">
  <img src="assets/loop.svg" alt="A correction becomes a lesson, both agents read it, the next job starts with it and gets checked. If the same thing is corrected again it becomes a stronger fix, which goes back into memory" width="860">
</picture>

They don't only wait to be corrected. After a real job, agent 1 also notes one thing that would've made it better. Small wording and rule fixes made during a chat go straight in and get reported. Anything that deletes, adds a tool or permission, or swaps a model isn't a small fix.

The script never saves the message itself, and agent 1 is asked not to quote it. It also refuses likely names, numbers and other sensitive details, but it's a word list with gaps, so keep the log private.

### One correction, both agents

Fix it with one and it carries over to the other. If it comes up again, the lesson didn't work, so it should turn into something harder to miss.

<picture>
  <source media="(max-width: 600px)" srcset="assets/knock-on-mobile.svg">
  <img src="assets/knock-on.svg" alt="One correction over time. Agent 1 fixes it and writes a lesson, the lesson loads for both agents next session, a repeat turns into a rule, a check or a script, and both agents work to the new rule. Bigger rule changes can go through the optional Upgrade Lab and a person’s approval" width="860">
</picture>

### Making a fix stick

A lesson relies on the agent remembering it. A rule relies on the agent following it. A check has a second pair of eyes looking for it, and a script runs by itself but only catches what it was written for. So if the same thing comes up twice, it should move up.

<picture>
  <source media="(max-width: 600px)" srcset="assets/steps-mobile.svg">
  <img src="assets/steps.svg" alt="Five steps, each harder to miss than the last: a one-off fix, a lesson, a rule, a check and a script. Each one relies on something different, from the person catching it again to the code covering the case" width="860">
</picture>

### Testing bigger changes

The [Upgrade Lab](.claude/skills/upgrade-lab/SKILL.md) is optional. It picks up to three problems from the lessons and notes, proposes small edits and tests them before asking for a yes. Each version goes through 22 jobs three times, next to a baseline with none of the kit's files. A script marks what it can, and the reviewer marks the rest without knowing which version wrote them.

The test kit runs in Claude Code. With Codex set up too, the same failure is tried in both, and an edit that makes either one worse gets dropped. If one can't run, its side counts as unproven. If the tests can't prove an edit, it comes through as a request instead. It burns a lot of tokens, so it's best saved for before a big change, and once a fortnight at most.

## How they check each other

Agent 1 doesn't sign off its own real work. A fresh reviewer goes first, working from the original request and, for files, a frozen copy. When the stakes are higher, [agent 2](START%20HERE.md#how-a-handoff-works) has a look too. The setup guide says [when that is](START%20HERE.md#what-works-in-each-tool), and it can be asked for on any job.

First thing the reviewer asks: did it open the thing, or is it just repeating a note? Then it goes through the figures, privacy, links and whether the work answers what was asked.

| | Double check | Full loop |
|:---|:---|:---|
| Use it when | The work's done and needs a second look | It needs to be finished and checked |
| What changes | Nothing, notes included | Agent 1 fixes what's found |
| Ends when | Each required checker has given one verdict | Nothing's left to fix now, or patching has stopped helping |

Not everything gets fixed. Otherwise it never ends.

| Priority | What counts | What happens |
|:---|:---|:---|
| Fix now | Happens in normal use, or is silent and serious | Reproduced as a failing test, fixed at the cause and checked again |
| Later | Needs a few unusual things at once, or is easy to see and undo | Goes on a list of known limits |

If two versions in a row fail their checks, stop patching. Take the clever part out, make it simpler, live with the limit or ask. The script counts by project, so renaming the note doesn't start the count again. And if a check failed, went out of date or couldn't run, it stays open and gets reported.

## What the tests showed

These are small samples from one Mac, so don't read too much into them.

- **The kit changed the results.** Across 19 everyday tasks on an earlier version, Claude scored 60 out of 100 without the kit and 87 with a fresh copy. GPT-5.6 scored 86 with a fresh copy in Cursor. Every kit run also picked up some rules already on the test machine.
- **A second reviewer finds more.** Four models reviewed code with 23 known faults. One review found 10 to 12 on average. Pairing Claude with Codex found 14 or 15, and two reviews by the everyday Codex model also found 14. Two of the models had helped find the faults in the first place.
- **Reviews started without being asked.** On three short planning prompts, Claude Code called the reviewer each time. Codex started a separate helper each time, though its log doesn't always name the role. An earlier version missed two out of three in Codex, but the test settings changed as well.

[Method and limits](docs/results.md) · [Review trials](docs/review.md)

## How a recommendation gets made

The [decision playbook](.claude/skills/cq-mode/playbooks/decision.md) rules out what isn't allowed before it looks at what's tempting. If two options change the same thing, they're one option. And they all get measured the same way.

Then the Red Team has a go at the front-runner. What's it assuming, and which of those would hurt most if they were wrong? It also pretends the whole thing failed six months on and works back to why.

The recommendation comes first, then the strongest case against it, the main risk, what would change the answer and what wasn't checked. Once a person makes the call, the choice, the reason and the assumption it rests on go in the [Decision Log](System/Decisions/Decision%20Log.md), so either agent can pick it up when new evidence turns up.

## What's a script and what's just a rule

Rules written in plain words get skipped. A script doesn't rely on the agent's memory. Hooks only run once they're trusted and loaded, though, and the handoff checks only run when a handoff is started. These are the main ones, and where each falls short.

| What it covers | How | Where it falls short |
|:---|:---|:---|
| Risky actions in connected apps | Asks first or blocks the call, depending on the tool | Works from a word list, so it can miss some. Doesn't see browser clicks or shell commands |
| Reviewing the right version | Given a frozen copy, agent 2 can't start until the brief names the version the first check saw | Skipped if there's no copy. Agent 1 writes that line, and can give a reason for no first check |
| Claimed test runs | When Codex checks, the answer lists the commands from its log | A listed command doesn't prove it tested the right thing |
| Missed reviews | One reminder if code changed and a review looks missing | Reminds once, then lets it finish |
| Closed folders | Agent 2 can't open them | Covers the main folders only, and doesn't limit agent 1 |

## What waits for a yes

Reading, drafting, research and checks just go ahead. Everything on the [always ask list](START%20HERE.md#what-counts-as-approval) needs its own yes in chat, for the version that was shown. If anything in it changes, it needs a new one.

"Clear my yeses" only covers ticked items in [Needs Your Yes](Inbox/Needs%20Your%20Yes.md) that haven't changed, can be undone and aren't on that list. Passwords and the final pay button always stay with a person.

## The roles

A quick question gets a quick answer. Plans, research, drafts and builds get a fresh reviewer. The rest only turn up when the work needs them.

| Role | What it does |
|:---|:---|
| Chief of Staff | Splits the work up and brings it back together |
| Researcher | Checks facts against the original sources |
| Red Team | Argues against the plan |
| Scout | Looks for opportunities that got missed |
| Builder | Writes and runs the code |
| Reviewer | Checks the work against the original request |
| Librarian | Files notes and finds duplicates |
| Coach | Spots repeat problems and suggests changes to test |

### Which model does what

If a mistake is easy to see and easy to undo, the lighter model does it. That's screens, wording, small clear fixes and first drafts.

If it could be wrong without anyone noticing, or it's hard to undo, it goes to the strongest one. That's sums that matter, deletes, building anything that'll run by itself and the final version of anything public. Not sure, or a bit of both? The strongest one takes the risky part.

This one's new. So far the lighter model has only built one small button for me, so i don't know yet what it saves or where it slips. It's also just a written rule. If a chat's on the wrong model, the agent should say so once, but i still have to switch it.

## What's in the folder

```text
AGENTS.md                 the rulebook both agents read
.claude/agents/           eight roles, one file each
.claude/skills/           playbooks, review steps and the Upgrade Lab
.claude/hooks/            Claude Code’s scripts
.codex/                   builds Codex’s roles and hooks from the same source
.agents/guards/           shared rules for risky actions and lessons
.agents/handoff/          runs the second check
.agents/review/           makes and compares review copies
.agents/jobs/             a small runner for timed jobs, off by default
.agents/tasks/            saves a note to GitHub from a cloud job
tasks/                    prompts for jobs that can run while i'm out
System/                   decisions, findings, handoffs and the test kit
Inbox/Needs Your Yes.md   requests waiting for a yes
```

## Notes on a phone, and jobs in the cloud

I used to keep all this in a cloud drive. Pain in the arse. Now the notes sit in a normal folder on my Mac, Obsidian Sync gets them on my phone, and a private GitHub repo lets jobs work on them while i'm out. Normal Claude chats can read and save them too. Documents and media stayed in the cloud drive.

You don't need any of it to start. [The notes guide](docs/notes-everywhere.md) has the steps, what to leave out and where it falls short.

## Install

Agent 1 and agent 2 are Claude Code and Codex at the moment, either way round. One is enough to start. Checking each other needs both.

It needs a Mac, Git, Python 3.8 or later and a signed-in Claude Code or Codex command line tool. Read the [setup guide](START%20HERE.md) and check the scripts before running them. The third command cuts the link to this repo.

```sh
git clone https://github.com/seeqeu/cqstack my-hq
cd my-hq
git remote remove origin
git remote -v
```

If the last command prints nothing, run the local checks.

```sh
python3 check.py
```

Both agents need to work in that same folder, with their hooks trusted, or the lessons won't carry over. Keep the notes private. [Start here](START%20HERE.md) covers permissions and [how to check a review works](START%20HERE.md#try-it).

## Known limits

- Nothing here measures whether the lessons cut repeat mistakes over time. The tests compare reviewers, and the kit against no kit.
- The full trip from a normal request in one agent, through the other and back, hasn't been tested on a clean Mac.
- When Claude Code is the second checker it reads the code but can't run it.
- Codex's reviewing roles are told to read only. That's an instruction, not a lock.
- Usage limits and missing permissions can leave a check open.
- Obsidian Sync and GitHub don't talk to each other. Something on the computer has to carry notes between them, and the script i use for that isn't in here.
- Built and tested on a Mac. An earlier version was scored in Cursor, but the full review process hasn't been tested there.

## About

I'm chris quevedo. Say hi on [linkedin](https://www.linkedin.com/in/siekeu/) or open an issue here.

The system, the rules and what counts as good are mine. Claude did a lot of the building and helped draft the tests. Codex worked on the review process and the docs.

The voice check borrows its method from [blader/humanizer](https://github.com/blader/humanizer). The lab comes from the Darwin Gödel Machine idea: change, test, keep only what's proven better.

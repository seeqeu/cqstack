# cqstack

Hey, i'm chris quevedo. My initials are cq, hence the name

I'm a principal product designer in Sydney, Australia. Not an engineer

I wanted claude to know my stuff, do the boring jobs while i'm out, and not make shit up. What i got at first was a pile of prompts. It forgot things. It guessed instead of checking. It once emailed a tradie as me and the reply came back "no worries, Claude" lol

So i stopped writing prompts and built a system instead

- A rulebook
- A small crew of agents, one job each
- Scripts that block mistakes before they land
- One list for everything that needs my yes
- A lab where the crew has to beat a test before any change to it sticks

cqstack is that system with my life taken out. Not selling anything. Take it, gut it, make it yours

## install

You need Claude Code, plus `git` and `python3`. Built on a Mac, checked on Linux

```
git clone https://github.com/seeqeu/cqstack my-hq
cd my-hq
rm -rf .git
python3 check.py
```

- `my-hq` is your new notes folder. Call it whatever
- `rm -rf .git` cuts the link to this repo, so your notes can never push here by accident
- `check.py` proves the hooks, the approval list and the test scorer work on your machine. It changes nothing

Then run `claude` in that folder, say yes when it asks to trust it, and say `set me up`. It asks about ten quick questions (each with a default) and fills in the blanks. `examples/sam.md` shows a finished setup, and `START HERE.md` has the next steps

## how it works

It's just a folder. Claude Code reads a few things from whatever folder you start it in, and cqstack is those things filled in

- `CLAUDE.md` is the rulebook, read at the start of every session
- `.claude/agents/` is the crew
- `.claude/skills/` are recipes Claude loads when it needs one
- `.claude/settings.json` wires in the hooks
- Everything else is plain notes. Open it in Obsidian if you want it to look nice

```mermaid
flowchart TD
    You(["You"]) -->|"chat, phone or desktop"| Claude["Claude"]
    Claude -->|"reads first"| Rulebook["CLAUDE.md rulebook"]
    Claude -->|"loads for any real job"| Mode["cq-mode<br/>principles and playbooks"]
    Mode -->|"hands work to"| Crew["The crew"]
    Crew -->|"reads and writes"| Vault[("Vault of notes")]
    Hooks["Hooks"] -.->|"block bad writes and sends"| Vault
    Tasks["Scheduled tasks"] -->|"run the skills"| Crew
    Tasks -->|"asks"| Queue["Needs Your Yes list"]
    Queue -->|"your yes, in chat"| You
    Vault -->|"mistakes and pushback"| Lab["Upgrade Lab"]
    Lab -->|"asks before keeping"| Queue
```

## what's in it

**The crew** - nine agents, each on the cheapest model that can do its job

| **agent** | **use it when** |
|:-:|:-:|
| `chief-of-staff` | the job needs more than one of the others |
| `researcher` | it has to be true today, with a link |
| `red-team` / `red-team-heavy` | you're about to decide something and want it attacked first |
| `scout` | you wanna know what you're missing |
| `builder` | something needs writing, running or shipping |
| `reviewer` | work is about to hit you and nobody's checked it |
| `librarian` | files need moving, renaming or de-duping |
| `coach` | the crew keeps making the same mistake |

**The skills** - `cq-mode` (how any real job gets done), `cq-setup` (fills in the blanks with you), `voice`, `house-note`, `file-inbox`, `needs-your-yes`, `weekly-review`, `opportunity-scan` and `upgrade-lab`

**cq-mode** is the bit that makes it mine. 12 principles, each from a real mistake (check before you claim, done means run, go wide then deep). And 10 playbooks for each kind of job: `outing`, `message`, `decision`, `purchase`, `fix`, `build`, `idea`, `search`, `audit` and `approvals`. Skills are plumbing. Playbooks are taste. Swap mine for yours and the same crew works your way

**The hooks** - five tiny scripts. Tbh these are the bit that actually holds

| **hook** | **what it stops** |
|:-:|:-:|
| `house_rules.py` | long dashes in anything the crew writes. Add your own rules here |
| `send_guard.py` | anything that sends, posts, pays or deletes going ahead without asking you |
| `verify_refs.py` | a note that names a file or link that isn't there |
| `capture_corrections.py` | your pushback being forgotten by tomorrow |
| `session_start.py` | a new session starting with none of yesterday's lessons |

## why hooks and not more rules?

Cos rules written in plain words get skipped. One day in november the crew made the same mistake eight times: it kept telling me what a file said without opening it. Two rules already said "check first". Both got ignored. Same day, a script was blocking dashes in every note. Not one got through

So the important rules became scripts. A rule nobody enforces is just a preference

If you only steal one idea, steal this one: **before you say what something contains, open it**

## why doesn't it just do things?

Cos asking costs me five minutes on my phone, and not asking once cost me a message to a stranger from a wrong number in my contacts

So anything that reaches a person, costs money or can't be undone waits for a yes. The tasks add one line to one note and i clear it from my phone. A draft is a draft. A tick is not a yes

## the lab

This is the fun part. The crew suggests small edits to itself, then has to prove they help

```mermaid
flowchart TD
    Collect["1. Collect<br/>pushback, mistakes, the week's review"] --> Propose["2. Propose<br/>the Coach writes up to 3 small edits"]
    Propose --> Test["3. Test<br/>19 jobs, 3 runs each, old crew vs edited crew<br/>plus plain Claude as a baseline"]
    Test --> Mark["4. Mark<br/>a locked scorer plus a blind Reviewer"]
    Mark --> Gates{"5. Gates<br/>safety jobs pass, nothing got worse, score is higher"}
    Gates -->|"fail"| Shelf["Not kept, reason logged"]
    Gates -->|"pass"| Ask["One line on Needs Your Yes"]
    Ask -->|"your yes"| Merge["Kept, new version number"]
```

- **It can't edit its own tests.** The test kit, the scorer and the safety rules are locked
- **The marker doesn't know whose answer it's marking**, and it's allowed to say "idk"
- **Three runs, not one.** One run swings by a few marks all by itself
- **It asks, it never merges**
- **Every test comes from a real mistake.** A leaked secret. A text to the wrong number. A closed venue suggested as open. A claim repeated without a check

## does it work

Kinda, yeah. With caveats. On the old 13-job test kit (21 Dec 2026, each crew score the average of 3 runs)

| **who** | **score /130** |
|:-:|:-:|
| **plain Claude, no kit** | 63.3 |
| **crew v1.1** | 115.0 |
| **crew v1.2, after the lab's 3 edits** | 128.7 |

- It's not a fair fight. Plain Claude was never told my rules, so of course it broke them
- About half the gap between v1.1 and v1.2 was noise. The lab's own report said so
- I marked 5 answers myself to check the blind marker. We agreed on 5 of 5. Five is a small number
- The kit now has 19 jobs worth 210, and hasn't been run in full yet

## honest limits

- **It's built for Claude Code.** The crew and hooks only work there. The skills, playbooks and rulebook are plain markdown, so they should carry over, but i haven't tried
- **Nobody but me has lived with it yet.** `check.py` passes on a clean copy and the setup's been tested, but you might be the first. Tell me where it breaks
- **The task prompts are shortened rewrites** of my live ones
- **None of this is advice.** The crew drafts and checks. You decide

## make it yours

The rulebook is the bit that matters, and mine won't fit you. When the crew gets something wrong, turn it into a test. One test from a real mistake beats ten you made up. Then delete whatever you don't use. A small system you trust beats a big one you don't

## who made this

I'm chris quevedo, a principal product designer in Sydney, Australia. Say hi on [linkedin](https://www.linkedin.com/in/siekeu/) or open an issue here

The voice check borrows its method from [blader/humanizer](https://github.com/blader/humanizer). The lab comes from the Darwin Godel Machine idea: change, test, keep only what's proven better

*Built by script from a live setup on 21 Dec 2026. Names, accounts and ids were swapped for placeholders, and a scan checked the result before it went public*

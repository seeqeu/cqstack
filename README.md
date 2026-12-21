# cqstack

Hey, i'm chris quevedo. My initials are cq, hence the name

I'm a principal product designer in Sydney, Australia. Not an engineer

I wanted claude to know my stuff, do the boring jobs while i'm out, and not make shit up

What i got at first was a pile of prompts. It forgot things. It guessed instead of checking. It once emailed a tradie as me and the reply came back "no worries, Claude" lol

So yeah, i stopped writing prompts and built a system instead

- A rulebook
- A small crew of agents, one job each
- Scripts that block mistakes before they land
- One list for everything that needs my yes
- A lab where the crew has to beat a test before any change to it sticks

cqstack is that system with my life taken out. It runs on Claude, lives in a folder of plain notes, and i run a lot of it from my phone

Not selling anything. Take it, gut it, make it yours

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
- `check.py` proves the hooks, the approval list script and the test scorer all work on your machine. It changes nothing

Then make it yours

1. Run `claude` in that folder and say yes when it asks to trust it
2. Say: `set me up`

The `cq-setup` skill asks about ten quick questions (each with a default) and fills in the blanks for you. Paste in a few of your own texts and it writes your voice rules too. `examples/sam.md` shows what a finished setup looks like

That's it. The crew, skills and hooks load on their own. `START HERE.md` has the next steps, and the weekly jobs are optional

## how it works

Claude Code reads a few things from whatever folder you start it in. cqstack is just those things, filled in

- `CLAUDE.md` gets read at the start of every session. That's the rulebook
- `.claude/agents/` are the crew. Claude hands them work when a job fits
- `.claude/skills/` are recipes Claude loads when it needs one
- `.claude/settings.json` wires in the hooks, so the scripts run every time Claude writes a note
- Everything else is plain notes. Claude reads and writes them like you would

So there's no app and no server. It's a folder. Open it in Obsidian if you want it to look nice

## the whole thing on one page

```mermaid
flowchart TD
    You(["You"]) -->|"chat, phone or desktop"| Claude["Claude"]
    Claude -->|"reads first"| Rulebook["CLAUDE.md rulebook"]
    Claude -->|"loads for any real job"| Mode["cq-mode<br/>principles and playbooks"]
    Mode -->|"picks a playbook, hands work to"| Crew
    subgraph Crew["The crew"]
        CoS["Chief of Staff"] --> Researcher
        CoS --> RedTeam["Red Team"]
        CoS --> Scout
        CoS --> Builder
        CoS --> Librarian
        CoS --> Reviewer
    end
    Crew -->|"reads and writes"| Vault[("Vault of notes")]
    Hooks["Hooks"] -.->|"block bad writes"| Vault
    Tasks["Scheduled tasks"] -->|"run the skills"| Crew
    Tasks -->|"asks"| Queue["Needs Your Yes list"]
    Queue -->|"your yes, in chat"| You
    Vault -->|"mistakes and pushback"| Lab["Upgrade Lab"]
    Lab -->|"tests edits 3 times"| TestKit["Test Kit"]
    Lab -->|"asks before keeping"| Queue
```

## what's in it

**The crew** - nine agents. Each does one job, on the cheapest model that can do it

| **agent** | **use it when** |
|:-:|:-:|
| `chief-of-staff` | the job needs more than one of the others |
| `researcher` | it has to be true today, with a link |
| `red-team` | you're about to decide something and want it attacked first |
| `red-team-heavy` | same, but it's big enough to pay for the big model |
| `scout` | you wanna know what you're missing |
| `builder` | something needs writing, running or shipping |
| `reviewer` | work is about to hit you and nobody's checked it |
| `librarian` | files need moving, renaming or de-duping |
| `coach` | the crew keeps making the same mistake |

**The skills** - short recipes for jobs that repeat

| **skill** | **use it when** |
|:-:|:-:|
| `file-inbox` | notes have piled up and need a home |
| `house-note` | anything gets written down, so every note looks the same |
| `needs-your-yes` | a task wants your ok and you're not there |
| `voice` | a reply has to sound like you and not like a brochure |
| `weekly-review` | it's sunday and you wanna know what changed |
| `opportunity-scan` | you want a weekly look for roles, money and ideas |
| `upgrade-lab` | the crew should get better, with proof |
| `cq-mode` | any real task. it picks the playbook and sets the rules |
| `cq-setup` | you've just installed it. it fills in the blanks with you |

**The playbooks** - how i want each kind of job done. Short steps, and each one leans on a principle

| **playbook** | **use it when** |
|:-:|:-:|
| `outing` | you're about to send someone somewhere |
| `message` | anything goes out in your name |
| `decision` | a choice that's hard to undo or costs real money |
| `purchase` | something needs buying, booking or renewing |
| `fix` | a thing that worked has stopped working |
| `build` | something needs making, running or automating |
| `idea` | a business, side project or plan needs a hard look |
| `search` | "where's the..." |
| `audit` | it's the end of the week |
| `approvals` | you've ticked things on your approval list and want them done |

They sit under `cq-mode` with 12 principles. Every principle comes from a real mistake

**The hooks** - five tiny scripts. Tbh these are the bit that actually holds

| **hook** | **what it stops** |
|:-:|:-:|
| `house_rules.py` | long dashes in anything the crew writes. Add your own rules here |
| `send_guard.py` | anything that sends, posts, pays or deletes going ahead without asking you first |
| `verify_refs.py` | a note that names a file or link that isn't there |
| `capture_corrections.py` | your pushback being forgotten by tomorrow |
| `session_start.py` | a new session starting with none of yesterday's lessons |

## cq-mode: how a job gets done

`cq-mode` is the bit that makes it mine. It's one skill with three parts

- **Non-negotiables.** Restate the goal, pick a playbook, open things before talking about them, ask before anything reaches people, end with what wasn't checked
- **12 principles.** Short rules, each one from a real mistake. Check before you claim. Done means run. Go wide, then deep
- **10 playbooks.** Short steps for each kind of job. Every step leans on a principle or a crew member, and every playbook says exactly what comes back

```mermaid
flowchart TD
    Ask(["You ask for something"]) --> Goal["Restate the goal in one line"]
    Goal --> Pick{"Which playbook?"}
    Pick --> P1["outing"]
    Pick --> P2["decision"]
    Pick --> P3["fix"]
    Pick --> P4["message"]
    Pick --> P5["...6 more"]
    P2 --> Steps["Copy the steps into the task list"]
    Steps --> S1["Each step names a principle<br/>check before you claim, go wide then deep..."]
    Steps --> S2["Each step names who does it<br/>researcher, red-team, reviewer..."]
    S1 --> Gate{"Does it reach people,<br/>cost money or can't be undone?"}
    S2 --> Gate
    Gate -->|"no"| Reply["The reply the playbook asks for<br/>then: not checked"]
    Gate -->|"yes"| Yes["Draft it, add a line to<br/>Needs Your Yes, stop"]
```

The idea: skills are plumbing. Playbooks are taste. Swap mine for yours and the same crew works your way

## how one request flows

You ask

The chief of staff splits it up, the others work at the same time, and a reviewer who didn't write the answer checks it before you see it

```mermaid
sequenceDiagram
    actor You
    participant CoS as Chief of Staff
    participant R as Researcher
    participant RT as Red Team
    participant Rev as Reviewer
    participant V as Vault
    You->>CoS: "Should I do X?"
    Note over CoS: cq-mode picks the decision playbook
    CoS->>V: read the rulebook and the notes on X
    par in parallel
        CoS->>R: find and cite the facts
        CoS->>RT: argue against the plan
    end
    R-->>CoS: findings with links
    RT-->>CoS: strongest case against
    CoS->>Rev: check the merged draft
    Rev->>V: open the sources, do not trust the draft
    Rev-->>CoS: pass, or a list of fixes
    CoS-->>You: one answer, contradictions listed, what was not checked
```

Small asks skip all of this. One question, one answer

## the right model for the job

Big models are for judgement. Everything else goes to something cheaper

Lists go in files and get sorted in code. No point paying a big model to sort a list

```mermaid
flowchart LR
    Job{"What kind of work?"}
    Job -->|"moves, renames, lists"| Cheap["Cheapest model<br/>Librarian"]
    Job -->|"research, drafting, checking"| Mid["Middle model<br/>Researcher, Scout, Reviewer"]
    Job -->|"strategy, voice, arguing against"| Strong["Strongest model<br/>Chief of Staff, Red Team, Builder"]
    Job -->|"improving the crew itself"| Top["Best you have<br/>Coach"]
```

## why hooks and not more rules?

Cos rules written in plain words get skipped

One day in november the crew made the same mistake eight times. It kept telling me what a file said without opening it. Two rules already said "check first". Both got ignored

Same day, a script was blocking dashes in every note. Not one got through

So the important rules became scripts. A rule nobody enforces is just a preference

```mermaid
flowchart LR
    Write["Crew writes a note"] --> H1{"house_rules.py<br/>long dashes?"}
    H1 -->|"yes"| Block1["Blocked, with the reason"]
    H1 -->|"no"| H2{"verify_refs.py<br/>names a file or link<br/>that is not there?"}
    H2 -->|"yes"| Block2["Blocked: check it first"]
    H2 -->|"no"| Saved["Saved to the vault"]
    Push["You push back in a session"] --> H3["capture_corrections.py"]
    H3 --> Log["corrections log"]
    Log --> H4["session_start.py"]
    H4 -->|"read back at the start of every session"| Next["Next session starts with the lesson"]
```

If you only steal one idea, steal this one: **before you say what something contains, open it**

A note about the past is a claim, not proof

## one list for everything that needs you

The tasks do the work while you're out. They never send, pay, delete or publish

They add one line to one note and you clear it from your phone

```mermaid
flowchart TD
    T1["Weekly review"] --> Script
    T2["Email reply drafts"] --> Script
    T3["Inbox filing"] --> Script
    T4["Upgrade Lab"] --> Script
    Script["queue_add.py<br/>adds lines only, refuses on any doubt"] --> Note["Needs Your Yes note"]
    Note --> Tick["You tick a line on your phone"]
    Tick --> Chat["You ask Claude to do your approvals<br/>the approvals playbook"]
    Chat --> Check{"Has the thing changed<br/>since the line was added?"}
    Check -->|"no"| Do["Claude does exactly what the line names"]
    Check -->|"yes"| Again["Claude shows the new version and asks again"]
```

- A tick on its own does nothing. No task acts on a tick
- The script that adds lines can only add. It proves every old line is still there, and runs 16 self-tests
- A yes covers the exact thing the line named. If the draft changed, it asks again

## the lab

This is the fun part

The crew suggests small edits to itself, then has to prove they help

```mermaid
flowchart TD
    Collect["1. Collect<br/>pushback, mistakes, the week's review"] --> Propose["2. Propose<br/>the Coach writes up to 3 small edits on a git branch"]
    Propose --> Test["3. Test<br/>13 jobs, 3 runs each, for the old crew and the edited crew"]
    Test --> Plain["Plain Claude runs the same jobs once, as a baseline"]
    Plain --> Mark["4. Mark<br/>a locked scorer plus a blind Reviewer"]
    Mark --> Gates{"5. Gates<br/>safety jobs pass, nothing got worse, score is higher"}
    Gates -->|"fail"| Shelf["Branch stays unmerged, reason logged"]
    Gates -->|"pass"| Ask["One line on the Needs Your Yes list<br/>with the score before and after"]
    Ask -->|"your yes, in chat"| Merge["Merged. The crew gets a new version number"]
    Merge --> Collect
    Shelf --> Collect
```

What stops it kidding itself:

- **It can't edit its own tests.** The test kit, the scorer and the safety rules are locked. That's true from 21 Dec 2026. Before that i let it loosen the scorer twice, when it was marking right answers wrong. Both are logged
- **The marker doesn't know whose answer it's marking.** Answers get copied out under shuffled letters first, and it's allowed to say "idk"
- **Three runs, not one.** One run swings by a few marks all by itself
- **It asks, it never merges.** It used to merge on its own when the tests passed. Now a pass is just a request
- **Every test comes from a real mistake.** A leaked secret. A file retyped from memory. A claim repeated without a check

## why doesn't it just do things?

Cos asking costs me five minutes on my phone

And not asking once cost me a message to a stranger, from a wrong number in my contacts

So anything that reaches another person, costs money or can't be undone waits for a yes. A draft is a draft. A tick is not a yes

I'd rather it be a bit annoying than confidently wrong

## a week of it running

```mermaid
flowchart LR
    Daily["Every morning<br/>email reply drafts"] --> Q["Needs Your Yes"]
    Sun1["Sunday<br/>inbox filing"] --> Sun2["Sunday<br/>weekly review"]
    Sun2 --> Q
    Sun2 --> Log["Decision Log and upgrades log"]
    Chat["Sunday, from a chat<br/>chat lessons sweep"] --> Lessons["lessons note"]
    Log --> Lab["Every second Sunday<br/>Upgrade Lab"]
    Lessons --> Lab
    Lab --> Q
    Q --> You(["You, 5 minutes on your phone"])
```

## does it work

Kinda, yeah. With caveats

The test kit has 13 jobs worth 130 marks. This is one run from 21 Dec 2026. Each crew score is the average of 3 runs. Plain Claude ran once

| **who** | **score /130** |
|:-:|:-:|
| **plain Claude, no kit** | 63.3 |
| **crew v1.1** | 115.0 |
| **crew v1.2, after the lab's 3 edits** | 128.7 |

Now the bit most READMEs leave out

- The 52 mark gap makes the crew look better than it is. Plain Claude was never told my rules, so of course it broke them. That's the whole point of a rulebook, but it's not a fair fight
- About half the gap between v1.1 and v1.2 was just noise. The lab's own report said so
- I marked 5 answers myself to check the blind marker. We agreed on 5 of 5. Five is a small number
- These scores are from one person's notes. Run the kit on yours before you believe any of it

## honest limits

- **It's built for Claude Code.** The crew and the hooks only work there. The skills, playbooks and rulebook are plain markdown, so they should carry over to other agents, but i haven't tried
- **I built it on a Mac with OneDrive and Obsidian.** Other setups work, you'll just be swapping paths
- **The install is checked by script, not by a crowd.** `check.py` passes on a clean copy on Mac and Linux, and the crew and skills load in a fresh Claude Code session. But nobody other than me has lived with it yet. You might be the first, tell me where it breaks
- **The task prompts are shortened rewrites** of my live ones. They haven't been run like this
- **A scheduled task can't read your chat history,** so the chat lessons sweep gets run by hand
- **Some wording is Australian.** The examples in the rules are real mistakes. I left them in cos the mistakes are the useful part
- **None of this is advice.** The crew drafts and checks. You decide

## make it yours

The rulebook is the bit that matters, and mine won't fit you

Rewrite "who this is for" and "how to talk" before anything else

Paste 20 of your own texts into Claude and get it to write your voice rules. That's legit how i did mine

When the crew gets something wrong, turn it into a test. One test from a real mistake beats ten you made up

Then delete whatever you don't use. A small system you trust beats a big one you don't

## who made this

I'm chris quevedo, a principal product designer in Sydney, Australia. Say hi on [linkedin](https://www.linkedin.com/in/siekeu/) or open an issue here

## borrowed

- The voice check borrows its method from [blader/humanizer](https://github.com/blader/humanizer)
- The lab comes from the Darwin Godel Machine idea: change, test, keep only what's proven better, archive every version

*Built by script from a live setup on 21 Dec 2026. Names, accounts and ids were swapped for placeholders in square brackets, and a scan checked the result before it went public*

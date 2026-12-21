# qstack

A personal AI crew that runs on Claude, lives in a folder of plain notes, and tests its own upgrades before it keeps them.

Most AI setups are a pile of prompts. This one is a small system: a rulebook, a crew of agents with one job each, hooks that block mistakes, one list for everything that needs your yes, and a lab that scores the crew against a fixed test kit before any change is kept.

It is the engine from a real working setup, with the personal parts taken out. Copy it, fill in the blanks, and point it at your own life and work.

## The whole thing on one page

```mermaid
flowchart TD
    You(["You"]) -->|"chat, phone or desktop"| Claude["Claude"]
    Claude -->|"reads first"| Rulebook["CLAUDE.md rulebook"]
    Claude -->|"hands work to"| Crew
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

Seven parts:

- **A vault.** One folder of markdown notes (Obsidian works well). It is the single source of truth. Claude reads it and writes to it.
- **A rulebook.** `CLAUDE.md` says how to talk to you, where things live, what is off-limits, and how work runs.
- **A crew.** Nine agents with one job each, on the cheapest model that can do the job.
- **Skills.** Short recipes for jobs that repeat: filing the inbox, the weekly review, writing in your voice.
- **Hooks.** Small scripts that block mistakes before they land.
- **One approval list.** Every scheduled task puts what needs your yes on one note.
- **A Lab.** The crew proposes small edits to itself, tests them, and asks before anything is kept.

## How one request flows

You ask for something. The Chief of Staff splits it, the specialists work in parallel, and a Reviewer who did not write the answer checks it before you see it.

```mermaid
sequenceDiagram
    actor You
    participant CoS as Chief of Staff
    participant R as Researcher
    participant RT as Red Team
    participant Rev as Reviewer
    participant V as Vault
    You->>CoS: "Should I do X?"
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

Small asks skip all this. One question gets one answer.

## The right model for the job

Big models are for judgement. Everything else goes to something cheaper.

```mermaid
flowchart LR
    Job{"What kind of work?"}
    Job -->|"moves, renames, lists"| Cheap["Cheapest model<br/>Librarian"]
    Job -->|"research, drafting, checking"| Mid["Middle model<br/>Researcher, Scout, Reviewer"]
    Job -->|"strategy, voice, arguing against"| Strong["Strongest model<br/>Chief of Staff, Red Team, Builder"]
    Job -->|"improving the crew itself"| Top["Best you have<br/>Coach"]
```

Lists go into files and get sorted in code. An agent reads a full note only when a judgement needs it.

## Rules that cannot be skipped

A rule written in prose gets skipped under load. A hook does not. Every note the crew writes passes through two checks first.

```mermaid
flowchart LR
    Write["Crew writes a note"] --> H1{"house_rules.py<br/>banned words or dashes?"}
    H1 -->|"yes"| Block1["Blocked, with the reason"]
    H1 -->|"no"| H2{"verify_refs.py<br/>names a file or link<br/>that is not there?"}
    H2 -->|"yes"| Block2["Blocked: check it first"]
    H2 -->|"no"| Saved["Saved to the vault"]
    Push["You push back in a session"] --> H3["capture_corrections.py"]
    H3 --> Log["corrections log"]
    Log --> H4["session_start.py"]
    H4 -->|"read back at the start of every session"| Next["Next session starts with the lesson"]
```

The idea behind `verify_refs.py`: before you say what something contains, open it. A note about the past is a claim, not evidence.

## One list for everything that needs you

Scheduled tasks do the work while you are away. They never act on anything that reaches other people or cannot be undone. They add one line to one note, and you clear it from your phone.

```mermaid
flowchart TD
    T1["Weekly review"] --> Script
    T2["Email reply drafts"] --> Script
    T3["Inbox filing"] --> Script
    T4["Upgrade Lab"] --> Script
    Script["queue_add.py<br/>adds lines only, refuses on any doubt"] --> Note["Needs Your Yes note"]
    Note --> Tick["You tick a line on your phone"]
    Tick --> Chat["You say: clear my yeses"]
    Chat --> Check{"Has the thing changed<br/>since the line was added?"}
    Check -->|"no"| Do["Claude does exactly what the line names"]
    Check -->|"yes"| Again["Claude shows the new version and asks again"]
```

- A tick alone does nothing. No task acts on a tick.
- The script proves every old line is still there and the note only grew. It runs 16 self-tests.
- A yes covers the exact thing the line named. A draft that changed needs a new yes.

## The Lab: a crew that improves itself, with a brake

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

What keeps it from fooling itself:

- **The Lab cannot edit its own tests.** The Test Kit, the fixtures, the scorer and the safety rules are on a protected list.
- **The Reviewer is blind.** It does not know which version it is marking, and it may answer "unknown".
- **Three runs, not one.** A single run swings by several marks on its own.
- **It asks. It never merges.** A pass is a request, not a change.
- **Every test is built from a real mistake.** A leaked secret. A file retyped from memory. A claim repeated without a check.

## A week of it running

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

## Does it work

The Test Kit has 13 jobs worth 130 marks. Scores from one run on 21 Dec 2026, each the mean of 3 runs:

| **Who** | **Score /130** |
|:-:|:-:|
| **Plain Claude, no kit** | 63.3 |
| **Crew v1.1** | 115.0 |
| **Crew v1.2 (after the Lab's 3 edits)** | 128.7 |

Read these with care:

- The gap between plain Claude and the crew is about 52 marks. Most of it is the crew knowing rules that plain Claude was never told: where secrets go, which folder is off-limits, when to stop and ask. That is the point of a rulebook, and it is also why the comparison flatters the crew.
- About half the gap between v1.1 and v1.2 was run-to-run noise. The Lab's own report said so.
- The blind Reviewer was checked against the owner's marks on 5 answers. They agreed on 5 of 5. That is a small sample.
- These are scores from one person's vault. Run the Test Kit on your own copy before you trust them.

## What is in the box

| **Path** | **What it is** |
|:-:|:-:|
| `CLAUDE.md` | The rulebook template. Fill in the blanks |
| `.claude/agents/` | The 9 crew agents |
| `.claude/skills/` | 7 skills: file-inbox, house-note, needs-your-yes, opportunity-scan, upgrade-lab, voice, weekly-review |
| `.claude/hooks/` | 4 hooks: style rules, dead-link check, pushback capture, session recall |
| `.claude/lab/score.py` | The Test Kit's auto-scorer |
| `.claude/settings.json` | Wires the hooks into Claude Code |
| `System/Lab/` | The Test Kit, its fixtures and a blank Scoreboard |
| `System/Settings.md` | One home for every path and id the tasks use |
| `Inbox/Needs Your Yes.md` | The approval list |
| `tasks/` | Prompts for 5 scheduled tasks |
| `START HERE.md` | Setup, step by step |

Placeholders are in square brackets: `[Owner]`, `[Employer]`, `[City]`, `[DRIVE_ID]` and so on. Search for `[` and fill them in.

## What is not here

- No notes. The vault this came from is private, and so is everything about money, health, family and work.
- No personal board (four agents that judge big life decisions) and no investing tools. They are built around one person's plans.
- No run history. The Scoreboard and logs are blank templates.

## Honest limits

- **It needs a paid Claude plan** with Claude Code, and scheduled tasks if you want the weekly jobs.
- **It was built on a Mac with OneDrive and Obsidian.** Other setups work, but you will need to swap paths.
- **Nobody has set this up from scratch yet.** The setup guide is untested. Expect rough edges and tell me where they are.
- **The task prompts are shortened rewrites** of the live ones and have not been run in this form.
- **Some wording is Australian,** and a few examples in the rules come from real mistakes. They are left in because the mistakes are the useful part.
- **Nothing here is advice.** The crew drafts and checks. You decide.

## Ideas borrowed

The voice check borrows its method from [blader/humanizer](https://github.com/blader/humanizer). The Lab is inspired by the Darwin Godel Machine idea: change, test, keep only what is proven better, archive every version.

## Next

Open `START HERE.md`.

*Built by script from a live setup on 21 Dec 2026. Names, accounts, ids and personal rules were swapped for placeholders, and a scan checked the result before it was published.*

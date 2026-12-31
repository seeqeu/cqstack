# Settings

**Type:** settings · **Status:** template · **Owner:** [Owner]

## Contents
- [[#How to use it]]
- [[#HQ in GitHub]]
- [[#Paths and ids]]

# How to use it

- One row per path, file id or folder that a scheduled task uses. A task looks the thing up here and does not carry its own copy.
- A file moves or gets replaced → fix its one row here. Nothing else changes.
- Where a task prompt says `[Settings: X]`, it means the row called X in the table below.
- Tasks that read HQ from GitHub use the first table. Tasks that read it through a drive connector use the second. Leave the one you don't use as it is.
- A file id survives a rename. A path survives a replaced file. Keep both where you can.

# HQ in GitHub

The repo's name goes in `.agents/tasks/repo.txt`. Paths count from the top of the clone.

| **What** | **Path in the clone** |
|:-:|:-:|
| **HQ rulebook (AGENTS.md)** | `AGENTS.md` |
| **Needs Your Yes note** | `Inbox/Needs Your Yes.md` |
| **Inbox folder** | `Inbox` |
| **needs-your-yes skill** | `.claude/skills/needs-your-yes/SKILL.md` |
| **voice skill** | `.claude/skills/voice/SKILL.md` |
| **System/Findings folder** | `System/Findings` |
| **upgrades.md** | `System/Findings/upgrades.md` |
| **Decision Log** | `System/Decisions/Decision Log.md` |

# Paths and ids

| **What** | **Kind** | **Where** | **Used by** |
|:-:|:-:|:-:|:-:|
| **HQ rulebook (AGENTS.md)** | path uri | `file:///[DRIVE_ID]/[path to HQ]/AGENTS.md` | every task |
| **Needs Your Yes note** | file id | `file:///[DRIVE_ID]/[ITEM_ID]` | every task |
| **Inbox folder** | folder id | `[ITEM_ID]` | every task |
| **needs-your-yes skill** | path uri | `file:///[DRIVE_ID]/[path to HQ]/.claude/skills/needs-your-yes/SKILL.md` | every task |
| **voice skill** | path uri | `file:///[DRIVE_ID]/[path to HQ]/.claude/skills/voice/SKILL.md` | every task |
| **System/Findings folder** | folder id | `[ITEM_ID]` | Weekly review, Chat lessons |
| **upgrades.md** | path uri | `file:///[DRIVE_ID]/[path to HQ]/System/Findings/upgrades.md` | Weekly review, Chat lessons |
| **Decision Log** | path uri | `file:///[DRIVE_ID]/[path to HQ]/System/Decisions/Decision Log.md` | Weekly review |
| **HQ on the computer** | local path | `[full path to the vault]` | Upgrade Lab |
| **HQ git history** | local path | `[full path to the vault]/.git`, or `~/Developer/hq.git` if HQ is in a cloud drive | Upgrade Lab |

*Template from cqstack, 21 Dec 2026. The live version this came from held about 30 rows, copied by script out of the task prompts.*

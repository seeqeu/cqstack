# Settings

**Type:** settings · **Status:** template · **Owner:** [Owner]

## Contents
- [[#How to use it]]
- [[#Paths and ids]]

# How to use it

- One row per path, file id or folder that a scheduled task uses. A task looks the thing up here and does not carry its own copy.
- A file moves or gets replaced → fix its one row here. Nothing else changes.
- Where a task prompt says `[Settings: X]`, it means the row called X in the table below.
- A file id survives a rename. A path survives a replaced file. Keep both where you can.

# Paths and ids

| **What** | **Kind** | **Where** | **Used by** |
|:-:|:-:|:-:|:-:|
| **HQ rulebook (CLAUDE.md)** | path uri | `file:///[DRIVE_ID]/[path to HQ]/CLAUDE.md` | every task |
| **Needs Your Yes note** | file id | `file:///[DRIVE_ID]/[ITEM_ID]` | every task |
| **Inbox folder** | folder id | `[ITEM_ID]` | every task |
| **needs-your-yes skill** | path uri | `file:///[DRIVE_ID]/[path to HQ]/.claude/skills/needs-your-yes/SKILL.md` | every task |
| **voice skill** | path uri | `file:///[DRIVE_ID]/[path to HQ]/.claude/skills/voice/SKILL.md` | every task |
| **System/Findings folder** | folder id | `[ITEM_ID]` | Weekly review, Chat lessons |
| **upgrades.md** | path uri | `file:///[DRIVE_ID]/[path to HQ]/System/Findings/upgrades.md` | Weekly review, Chat lessons |
| **Decision Log** | path uri | `file:///[DRIVE_ID]/[path to HQ]/System/Decisions/Decision Log.md` | Weekly review |
| **HQ on the computer** | local path | `[full path to the vault]` | Upgrade Lab |
| **HQ git history** | local path | `~/Developer/hq.git` | Upgrade Lab |

*Template from the HQ Kit, 21 Dec 2026. The live version this came from held about 30 rows, copied by script out of the task prompts.*

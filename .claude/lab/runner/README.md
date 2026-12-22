# Lab runner

**Type:** tool · **Used by:** the upgrade-lab skill and [[Test Kit]]

## Contents
- [[#What it does]]
- [[#How to run it]]

# What it does

Runs each Test Kit job in its own fresh headless Claude Code session (`claude -p`), with no connectors, no web and no deletes. One job, one session, so no job can see another's answer.

# How to run it

1. Copy `System/Lab/fixtures/` into a run folder: inside the vault for a crew run, outside it for a rulebook-only or plain run.
2. Try one job first: `python3 .claude/lab/runner/run_one.py crew r1 01 --folder <run folder> --dry-run` prints the command without starting Claude.
3. For a full run, write `queue.txt` next to `go.py`, one job per line, tab-separated: arm (crew, rulebook or plain), run name (r1), job number (01 to 22), run folder. Then `python3 .claude/lab/runner/go.py`. It runs 6 at a time.
4. Score each run folder with `python3 .claude/lab/score.py <run folder>`, then the blind Reviewer.

The models per role are set in `run_one.py`. Change them to what you have. A full run of 22 jobs costs real money: say the cost first.

*Shipped with cqstack on 22 Dec 2026.*

# Handoffs

The lead does the work and makes the fixes. The other tool checks one specific version. See [the rulebook](../../AGENTS.md) for when it is needed and [the handoff skill](../../.claude/skills/handoff/SKILL.md) for the full instructions.

## Make the brief

Use the six headings below. Replace the example, including the code, with the original request and actual results. For a build, make a separate [review copy](../../START%20HERE.md#test-a-review) per checker and compare the version codes first.

```md
# Goal
"Check the café offer against the advertised prices in this test project."
# What's done
Fresh reviewer checked: 0123456789
List the tests that ran and what wasn't checked.
# Files touched
The supplied café copy only.
# Decisions
Whole positive quantities only.
# What's next
Does this still do what the owner asked for? Name anything it leaves out.
Read the offer. If able, run python3 test_price.py and report the receipt and exit status.
# What not to do
No edits to the original. No external actions.
```

## Choose one route

For an ordinary round, save the brief as a new dated Markdown note here. Run one of these from the kit root, substituting the actual paths.

```sh
python3 .agents/handoff/handoff.py codex "System/Handoffs/your-note.md" --copy "/path/to/copy"
python3 .agents/handoff/handoff.py claude "System/Handoffs/your-note.md" --copy "/path/to/copy"
```

Claude Code leads with the first command. Codex leads with the second. The wrapper can append the result to the note. It doesn't put old files back. If the original changes during review, check what changed before relying on the result.

For Double Check, make a temporary folder outside this project. Save the brief there and use the absolute path. This prints the verdict. It keeps local state outside the project and leaves the handoff notes alone.

```sh
python3 .agents/handoff/handoff.py codex "/path/to/brief.md" --double-check --copy "/path/to/copy"
python3 .agents/review/scratch.py verify "/path/to/copy"
```

Substitute `claude` when Codex leads. Only the lead can start a round. Keep the checks for each job sequential. Use a new copy after changing the work. A failed or stale check stays open. The result never authorises a send or push.

## Parallel handoffs

Three jobs can run at once in one local handoff state folder. Three can go to Codex, or two to Codex and one to Claude. Scheduled Codex drafts and Double Check use the same slots. A fourth launch stops straight away. Nothing queues or retries automatically. Wait for a slot, then retry the open check. Parallel jobs can use up your allowance sooner.

Use a different brief path and a separate copy for each job. The wrapper refuses overlapping use of the same brief or copy. It can't tell if two different briefs describe the same job. The cap counts simultaneous handoffs, regardless of the number of rounds a job has already had.

Ordinary rounds keep local status and the latest tool log per brief under `~/.cqstack/handoff/jobs/` by default. Keep those logs private. When upgrading, finish active jobs first. Existing notes keep their round numbers. Old shared approvals aren't imported, so a previously checked job may need another review.

For a supported Python build, include the [separate test result](../../START%20HERE.md#run-the-same-python-test-from-either-tool) in the brief. Name who ran it, the version, command, exit status and any receipt.

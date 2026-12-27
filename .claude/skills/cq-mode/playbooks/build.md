### build

**goal:** The smallest thing that does the job, proved working, that someone else could rerun

1. Say the one-line answer first. Maybe it doesn't need building (answer the shape they asked)
2. Read the project's own AGENTS.md, CLAUDE.md or README and follow it
3. Four or more steps: write a plan in System/Plans first, update it as you go
4. Hand it to the `builder`. Small commits. Code lives outside the vault
5. Tests never touch the real world: no real messages, payments or reminders from a test
6. Force one real run and read the output. Compare with what was asked and list every difference (done means run)
7. The lead applies the checks in AGENTS.md under How work runs. Never push or publish without a yes (ask before it reaches people)

**never:** "Installed" reported as "working". A scheduled job that's never been run once. Code inside the vault

**reply:** What it does, how you proved it, what's different from what was asked, how to rerun it. Then "not checked:"

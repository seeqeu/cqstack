### approvals

**goal:** Do exactly what [Owner] said yes to, nothing more

Tasks that need a yes add one line to the approval list (`Inbox/Needs Your Yes.md`). [Owner] ticks the ones they're happy with, then tells Claude to go. This is what Claude does next

1. Read the approval list. List the ticked lines and the ones marked "no"
2. For each ticked line: has the thing it names changed since the line was added? A draft edited, a branch with new commits, a price moved. If yes, show the new version and ask again (ask before it reaches people)
3. Do each unchanged ticked line exactly as written. One at a time. Check each worked before the next (done means run)
4. Remove answered lines (yes and no) from the list. Leave everything else alone
5. Log any decision in the Decision Log

**never:** Act on a tick for something that changed. Do more than the line names. Remove a line nobody answered

**reply:** What you did for each line, anything you held back and why. Then "not checked:"

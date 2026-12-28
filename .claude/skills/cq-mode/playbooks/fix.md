### fix

**goal:** The real cause found and fixed, proved with the same check that showed it was broken

1. Reproduce it. See it fail yourself before touching anything
2. Open the output that shows the failure: the log, the run result, the error. A "failed" label is a claim, read what's under it (check before you claim)
3. List the possible causes. Rule them out one at a time with evidence. Two failed endpoints is evidence about two endpoints, not about whether the data exists
4. Fix the cause, not the symptom. The smallest fix the evidence supports
5. Run the same check that showed it broken. It passes now (done means run)
6. Sort what else you find. Fix now: it will happen in normal use, or it's silent and serious (money, lost data, privacy). Everything else goes on a known limits list
7. Stop when nothing is left to fix now. Two versions failed in a row: take the clever part out or make it simpler, don't patch it again. Full rules: the `handoff` skill, "How we fix things and when we stop"
8. If the same thing has broken before, make the fix a script or a check, not a note (enforced beats written)

**never:** "Should be fixed now" without a run. A fix for a cause you guessed. Retrying the same failing thing a third time

**reply:** What broke, the cause and how you know, the fix, and the output that proves it. Then "not checked:"

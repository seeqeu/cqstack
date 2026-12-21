# Note-keeping

**Type:** plan · **Owner:** [Owner] · **Updated:** 14 Sep 2026

## Contents
- [[#At session start]]
- [[#At session end]]

# At session start

1. Read the 3 most recent files in `notebook/`, sorted by filename date, for continuity on active threads.
2. Scan the notebook index for tags matching the current request, then read only those.
3. Don't surface a past note unless it's relevant.

# At session end

Write `notebook/YYYY-MM-DD-slug.md` with the day's context, decisions and open questions. Then append one line to the notebook index: filename, subject, tags.

- slug is a 3 to 5 word kebab-case summary
- Same date collisions get -2, -3
- Skip if the session was purely casual

*Written by Claude on 14 Sep 2026.*

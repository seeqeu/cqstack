"""Writes the result of the last sync to the log.

The sync itself saves its result in last-run.json. This runs straight after it.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))

with open(os.path.join(HERE, "last-run.json")) as f:
    run = json.load(f)

with open(os.path.join(HERE, "sync-log.txt"), "a") as log:
    log.write(f"--- {run['time']}\n")
    if run["ok"]:
        log.write(f"synced {run['notes_synced']} notes\n")
    else:
        log.write(f"error: {run['error']}\n")
        log.write("CLASH: same note changed in two places\n")

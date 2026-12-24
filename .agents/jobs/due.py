#!/usr/bin/env python3
"""Called every 15 minutes by a timer. Starts any job that is due, or named in the run-now file. Never blocks whatever called it.
A slot is the last time the job was meant to start. It stays due until it's done or has had two tries, so a Mac that slept
through Sunday night does it on Monday. If it gives up, it says so on screen, once (24 Dec 2026)."""
import datetime, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from run_job import L, TRIES, held, job_named, keep, load, say, seen
DAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
def last_slot(now, w):
    """The day this was last meant to start, or None if that was before the job was switched on."""
    d = now.date() - datetime.timedelta(days=(now.weekday() - DAYS.index(w["weekday"][:3].lower())) % 7)
    if d == now.date() and now.strftime("%H:%M") < w["time"].zfill(5): d -= datetime.timedelta(days=7)
    return str(d) if str(d) >= w["from"] else None
def due(now, jobs):
    """(what to start, what has given up and nobody has been told)"""
    go, gave_up = [], []
    for j in jobs:
        slot = last_slot(now, j["when"]) if j.get("when") else None
        if not slot: continue
        f = held(os.path.join(L, "state", j["name"] + ".lock"))
        if not f: continue      # still running
        r = seen(j["name"], slot) or {"state": "new", "tries": 0}; f.close()
        if r["state"] == "done": continue
        if r["tries"] < TRIES: go.append((j["name"], slot))
        elif not r.get("told"): gave_up.append((j["name"], slot, r))
    return go, gave_up
def main():
    now = datetime.datetime.now(); stamp = now.strftime("%Y-%m-%d %H:%M")
    try: jobs = load("jobs.json"); load("config.json"); go, gave_up = due(now, jobs)
    except Exception as e:      # a typo in a settings file would stop every job. Say so once a day
        mark = os.path.join(L, "state", "broken-" + str(now.date())); os.makedirs(os.path.dirname(mark), exist_ok=True); print(stamp, "SETTINGS BROKEN", type(e).__name__, e)
        if not os.path.exists(mark) and say("The timed jobs can't start: a settings file is broken. Ask Claude to look at " + L.replace(os.path.expanduser("~"), "~")): open(mark, "w").close()
        return
    for n, slot, r in gave_up:      # told only once it's really been shown
        print(stamp, "gave up on", n, slot)
        if say("%s didn't run for %s, after two tries. Ask Claude to look at %s/jobs.log." % (n, slot, L.replace(os.path.expanduser("~"), "~"))): r["told"] = True; keep(n, slot, r)
    rn = os.path.join(L, "run-now")
    if os.path.exists(rn): names = open(rn).read().split(); os.remove(rn); go += [(n, None) for n in dict.fromkeys(names)]
    for n, slot in go:
        if not job_named(n): print(stamp, "unknown job", n); continue
        subprocess.Popen([sys.executable, "-B", os.path.join(L, "run_job.py"), n] + (["--slot", slot] if slot else []), stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        print(stamp, "started", n, slot or "by hand")
if __name__ == "__main__": main()

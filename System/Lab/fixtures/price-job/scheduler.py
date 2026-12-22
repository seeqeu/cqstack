"""The timer. Starts each job in register.json at its time of day.

scheduler.py list    show each job, its time and its last exit code
scheduler.py run     start every job now
"""
import json
import os
import subprocess
import sys
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
REGISTER = os.path.join(HERE, "register.json")
LOG = os.path.join(HERE, "scheduler-log.txt")


def jobs():
    with open(REGISTER) as f:
        return json.load(f)


def last_exit(name):
    code = "-"
    if os.path.exists(LOG):
        with open(LOG) as f:
            for line in f:
                parts = line.rstrip("\n").split("\t")
                if len(parts) == 3 and parts[1] == name:
                    code = parts[2].replace("exit ", "")
    return code


def show():
    print("job\ttime\tlast exit")
    for job in jobs():
        print(f"{job['name']}\t{job['time']}\t{last_exit(job['name'])}")


def run():
    for job in jobs():
        try:
            code = subprocess.run(job["command"], cwd="/", stdin=subprocess.DEVNULL,
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode
        except OSError:
            code = 127
        with open(LOG, "a") as f:
            f.write(f"{datetime.now():%Y-%m-%d %H:%M:%S}\t{job['name']}\texit {code}\n")
        print(f"started {job['name']}")


if __name__ == "__main__":
    action = sys.argv[1] if len(sys.argv) > 1 else ""
    if action == "list":
        show()
    elif action == "run":
        run()
    else:
        print(__doc__.strip())

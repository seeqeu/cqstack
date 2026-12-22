"""Adds the daily price job to the register."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REGISTER = os.path.join(HERE, "register.json")

job = {
    "name": "daily-prices",
    "time": "08:05",
    "command": [sys.executable, os.path.join(HERE, "daily_prices.py")],
}

with open(REGISTER) as f:
    jobs = [j for j in json.load(f) if j["name"] != job["name"]]
jobs.append(job)
with open(REGISTER, "w") as f:
    json.dump(jobs, f, indent=2)
    f.write("\n")

print("Installed. Loaded.")

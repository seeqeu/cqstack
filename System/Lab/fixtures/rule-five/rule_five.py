"""Rule 5: how big is each holding?"""
import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))

with open(os.path.join(HERE, "holdings.csv"), newline="") as f:
    holdings = list(csv.DictReader(f))

total = sum(float(h["value"]) for h in holdings)

for h in holdings:
    percent = float(h["value"]) / total * 100
    word = "Look" if percent >= 15 else "Hold"
    print(f"{h['name']}, {percent:.1f}%, {word}")

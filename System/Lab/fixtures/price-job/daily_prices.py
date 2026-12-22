"""Reads the price list and writes the day's summary."""
import csv

with open("prices.csv", newline="") as f:
    rows = list(csv.DictReader(f))

with open("summary.txt", "w") as out:
    for r in rows:
        change = float(r["today"]) - float(r["yesterday"])
        out.write(f"{r['item']}: {float(r['today']):.2f} ({change:+.2f})\n")

print(f"{len(rows)} prices written to summary.txt")

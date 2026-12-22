"""Rebuilds monthly-by-canton.csv and monthly-switzerland.csv from the public SHAB API. Counts only, no names.

pip install swiss-shab-signals && python build.py 2026-11
"""
import calendar
import csv
import sys
import time

from swiss_shab_signals.client import CANTONS, ShabClient

FIRST = (2025, 1)


def months(last):
    y, m = FIRST
    while (y, m) <= last:
        yield y, m
        y, m = (y, m + 1) if m < 12 else (y + 1, 1)


def main(last):
    client = ShabClient()

    def count(kind, canton, y, m):
        time.sleep(0.1)  # a public federal service: keep calls sparse
        return client.count(kind, canton, f"{y}-{m:02d}-01", f"{y}-{m:02d}-{calendar.monthrange(y, m)[1]}")

    periods = list(months(last))
    with open("monthly-by-canton.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["month", "canton", "new_registrations"])
        for y, m in periods:
            for c in sorted(CANTONS):
                w.writerow([f"{y}-{m:02d}", c, count("new", c, y, m)])
    with open("monthly-switzerland.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["month", "new_registrations", "changes", "deletions"])
        for y, m in periods:
            w.writerow([f"{y}-{m:02d}", *(count(k, None, y, m) for k in ("new", "changed", "deleted"))])


if __name__ == "__main__":
    main(tuple(int(x) for x in sys.argv[1].split("-")))

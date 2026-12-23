"""Download month-end rates to rates.csv (CLP per unit). Already run; only needed to refresh."""
import csv
import json
import urllib.request

DATES = ["2025-12-31", "2026-01-31", "2026-02-28", "2026-03-31", "2026-04-30", "2026-05-31",
         "2026-06-30", "2026-07-31", "2026-08-31", "2026-09-30", "2026-10-31", "2026-11-30"]
CODES = ["usd", "cop", "ars", "mxn", "brl", "pen"]
URL = "https://cdn.jsdelivr.net/npm/@fawazahmed0/currency-api@{}/v1/currencies/usd.min.json"

with open("rates.csv", "w", newline="", encoding="utf-8") as out:
    writer = csv.writer(out)
    writer.writerow(["date", *CODES])
    for date in DATES:
        with urllib.request.urlopen(URL.format(date), timeout=30) as response:
            data = json.load(response)
        assert data["date"] == date, data["date"]
        per_usd = data["usd"]
        writer.writerow([date, *(f"{per_usd['clp'] / per_usd[c]:.8f}" for c in CODES)])

#!/usr/bin/env python3
"""Rebuilds the prices in docs/HOSTING.md from Amazon's public price list (S3 Glacier Deep Archive, US East).

  python3 tools/hosting_prices.py            update the page
  python3 tools/hosting_prices.py --check    only say whether it's out of date (exit code 1)

Stops without changing anything if a price is missing, or has more than doubled or halved since last time."""
import csv, os, re, sys, urllib.request
from decimal import Decimal as D, ROUND_HALF_UP

TIMES = 3  # hosted price = this many times Amazon's price
URL = "https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/{}/current/us-east-1/index.csv"
WANT = {  # name: (price list, usage type, operation, unit)
    "storage": ("AmazonS3GlacierDeepArchive", "TimedStorage-GDA-ByteHrs", "", "GB-Mo"),
    "upload": ("AmazonS3GlacierDeepArchive", "Requests-GDA-Tier1", "PutObject", "Requests"),
    "bulk": ("AmazonS3GlacierDeepArchive", "Bulk-Retrieval-Bytes", "DeepArchiveRestoreObject", "GB"),
    "standard": ("AmazonS3GlacierDeepArchive", "Standard-Retrieval-Bytes", "DeepArchiveRestoreObject", "GB"),
    "transfer": ("AWSDataTransfer", "DataTransfer-Out-Bytes", None, "GB")}
PAGE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs", "HOSTING.md")
START, END = "<!-- prices: made by tools/hosting_prices.py, don't edit by hand", "<!-- end of prices -->"

def fetch():
    P, dates = {}, {}
    for offer in sorted({w[0] for w in WANT.values()}):
        folder = os.environ.get("PRICE_LISTS")  # for tests: read saved lists instead
        if folder: text = open(f"{folder}/{offer}.csv", encoding="utf-8").read()
        else: text = urllib.request.urlopen(URL.format(offer), timeout=60).read().decode("utf-8")
        lines = text.splitlines(); at = next(i for i, l in enumerate(lines) if l.startswith('"SKU"'))
        dates[offer] = next(l for l in lines[:at] if "Publication Date" in l).split('"')[3][:10]; rows = list(csv.DictReader(lines[at:]))
        for name, (o, usage, op, unit) in WANT.items():
            if o != offer: continue
            found = {D(r["PricePerUnit"]) for r in rows if r["TermType"] == "OnDemand" and r["usageType"] == usage and r["Unit"] == unit and r["Currency"] == "USD" and r["StartingRange"] == "0" and (op is None or r["operation"] == op) and (offer != "AWSDataTransfer" or (r["From Location"], r["To Location"]) == ("US East (N. Virginia)", "External"))}
            if len(found) != 1 or min(found) <= 0: sys.exit(f"Expected one price for {name}, found {len(found)}. Nothing was changed.")
            P[name] = found.pop()
    return P, max(dates.values())

def exact(x):
    s = f"{x.normalize():f}"; whole, _, part = s.partition("."); return f"${whole}.{part.ljust(2, '0')}"
cents = lambda x: f"${x.quantize(D('.01'), ROUND_HALF_UP):,}"

def page(P, date):
    down = {k: P[k] + P["transfer"] for k in ("bulk", "standard")}; up = P["upload"] * 1000
    row = lambda name, x, unit: f"| {name} | {exact(x)} {unit} | **{exact(x * TIMES)} {unit}** |"
    year = lambda gb: cents(P["storage"] * gb * 12 * TIMES); send = lambda n: cents(P["upload"] * n * TIMES); get = lambda gb: cents(down["bulk"] * gb * TIMES)
    return f"""{START} | {' '.join(f'{k}={v.normalize():f}' for k, v in P.items())} -->
| | Amazon's price | Hosted price ({TIMES}x) |
|---|---|---|
{row("**Storage**", P["storage"], "per GB a month")}
{row("**Upload**", up, "per 1,000 files")}
{row("**Download**, ready within about 48 hours", down["bulk"], "per GB")}
{row("**Download**, ready within about 12 hours", down["standard"], "per GB")}

Prices are in US dollars, before tax, from Amazon's price list of {date}. The download price is Amazon's retrieval fee ({exact(P["bulk"])} or {exact(P["standard"])} per GB) plus its data transfer fee ({exact(P["transfer"])} per GB).

## What that comes to

| | 100 GB, 20,000 files | 500 GB, 90,000 files |
|---|---|---|
| Storage | {year(100)} a year | {year(500)} a year |
| Upload, once | {send(20000)} | {send(90000)} |
| **Download everything, once** | **{get(100)}** | **{get(500)}** |
{END}"""

if __name__ == "__main__":
    text = open(PAGE, encoding="utf-8").read(); a, b = text.find(START), text.find(END)
    if a < 0 or b < a: sys.exit("The price markers are missing from docs/HOSTING.md. Nothing was changed.")
    old = {k: D(v) for k, v in re.findall(r"(\w+)=([\d.]+)", text[a:text.index("-->", a)])}; P, date = fetch(); new = page(P, date)
    for k, v in P.items():
        if k in old and not old[k] / 2 <= v <= old[k] * 2: sys.exit(f"The {k} price went from {old[k]} to {v}. Check it by hand. Nothing was changed.")
    # a new list with the same prices isn't a change
    undated = lambda s: re.sub(r"price list of [\d-]+", "", s)
    if undated(new) == undated(text[a:b + len(END)]): print("Prices are up to date."); sys.exit(0)
    for k, v in P.items():
        if k in old and old[k] != v: print(f"{k}: {old[k]} -> {v}")
    if "--check" in sys.argv: print("The price page is out of date."); sys.exit(1)
    open(PAGE, "w", encoding="utf-8").write(text[:a] + new + text[b + len(END):]); print("Updated docs/HOSTING.md")

#!/usr/bin/env python3
"""KeepAlbumInRemote. List photos and videos on an Android phone that haven't been backed up yet.

  python3 sync_check.py        needs adb, and USB debugging allowed on the phone

It compares the phone with synced-files.csv, so nothing on the drive is scanned again. Files removed in an
earlier review count as handled and don't come back. It only reads the phone. New files go in new-files.csv.
"""
import csv, os, subprocess, sys, time, collections
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = "/sdcard/"; FOLDERS = ["DCIM", "Pictures", "Movies"]
ENC = dict(newline="", encoding="utf-8-sig", errors="surrogateescape")

def clean(path):  # Windows-format drives drop dots and spaces at the end of folder names
    *d, f = path.split("/"); return "/".join([x.rstrip(". ") for x in d] + [f])

def compare(phone, done):
    """phone: (path, size, modified). Returns new, changed, moved, handled count."""
    full = {(clean(r["phone_path"]), int(r["size"]), int(r["modified"])) for r in done}
    paths = {k[0] for k in full}; names = {(k[0].split("/")[-1], k[1], k[2]) for k in full}
    new, changed, moved, ok = [], [], [], 0
    for p, s, m in phone:
        c = clean(p)
        if (c, s, m) in full: ok += 1
        elif (c.split("/")[-1], s, m) in names: moved.append((p, s, m))
        elif c in paths: changed.append((p, s, m))
        else: new.append((p, s, m))
    return new, changed, moved, ok

def read_phone():
    cmd = "find " + " ".join(ROOT + f for f in FOLDERS) + " -type f -exec stat -c '%s|%Y|%n' {} +"
    try: r = subprocess.run(["adb", "exec-out", cmd], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=300)
    except FileNotFoundError: sys.exit("adb isn't installed. On a Mac: brew install android-platform-tools")
    out = [l.split("|", 2) for l in r.stdout.decode("utf-8", "surrogateescape").split("\n") if l.count("|") >= 2]
    if not out: sys.exit("Can't read the phone. Connect it, unlock it and allow USB debugging.\n" + r.stderr.decode()[:200])
    return [(p[len(ROOT):], int(s), int(m)) for s, m, p in out]

def main():
    with open(os.path.join(HERE, "synced-files.csv"), **ENC) as f: done = list(csv.DictReader(f))
    phone = [x for x in read_phone() if not any(d.startswith(".") for d in x[0].split("/"))]
    new, changed, moved, ok = compare(phone, done)
    print(f"On the phone: {len(phone):,}   already handled: {ok:,}   only moved to another album: {len(moved):,}")
    print(f"New: {len(new):,} ({sum(x[1] for x in new) / 2**30:.2f} GB)   changed since the last sync: {len(changed):,}")
    for a, n in collections.Counter("/".join(x[0].split("/")[:-1]) for x in new + changed).most_common(20): print(f"  {n:6,}  {a}")
    with open(os.path.join(HERE, "new-files.csv"), "w", **ENC) as f:
        w = csv.writer(f); w.writerow(["status", "phone_path", "size", "modified"])
        for t, l in (("new", new), ("changed", changed)):
            for p, s, m in l: w.writerow([t, p, s, time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(m))])
    print("Full list: new-files.csv. Nothing was copied.")

if __name__ == "__main__": main()

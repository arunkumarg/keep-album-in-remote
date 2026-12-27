#!/usr/bin/env python3
"""KeepAlbumInRemote. Count what the clean-up has removed, for the library's Summary page.   python3 summary.py
Reads the review folder only. Totals stay on record after you empty that folder."""
import json, os, time
H = os.path.dirname(os.path.abspath(__file__)); X = os.path.expanduser; cfg = json.load(open(H + "/library.config.json")); R = X(cfg["review"]); F = H + "/cleanup-summary.json"
PH = {".jpg", ".jpeg", ".heic", ".png", ".gif", ".webp", ".bmp", ".tif", ".tiff", ".dng"}; VI = {".mov", ".mp4", ".m4v", ".3gp", ".avi", ".mts", ".vob", ".mkv", ".mpg", ".wmv"}
NAMES = {"Duplicates": "Exact duplicates", "Dont-want": "Marked \"Don't want\" in the library", "Blurry": "Blurry", "Unclear": "Unclear, dark or blank", "Web-images": "Memes, screenshots and web images", "Short-videos": "Very short videos", "Live-Photo-clips": "Live Photo clips without their photo", "Check-date": "No reliable date", "Junk": "Junk and hidden thumbnails"}
old = json.load(open(F)) if os.path.exists(F) else {}; was = {r["folder"]: r for r in old.get("removed", [])}; rows = []
if not os.path.isdir(R) and not was: raise SystemExit("No review folder at " + R)
for d in sorted(set(was) | {e for e in (os.listdir(R) if os.path.isdir(R) else []) if os.path.isdir(os.path.join(R, e))}):
    p = v = o = b = 0
    for a, _, fs in os.walk(os.path.join(R, d)):
        for f in fs:
            if f.startswith("._") or f == ".DS_Store": continue
            e = os.path.splitext(f)[1].lower(); b += os.lstat(os.path.join(a, f)).st_size; p += e in PH; v += e in VI; o += e not in PH and e not in VI
    n = dict(folder=d, name=NAMES.get(d, d), photos=p, videos=v, other=o, bytes=b); k = was.get(d)
    if k and k["photos"] + k["videos"] + k["other"] > p + v + o: n = dict(k, name=n["name"])  # emptied since: keep the record
    rows.append(dict(n, here=p + v + o))
rows.sort(key=lambda r: (r["folder"] == "Junk", -r["photos"] - r["videos"]))
json.dump(dict(old, counted=time.strftime("%Y-%m-%d %H:%M"), removed=rows), open(F + ".tmp", "w"), indent=1); os.replace(F + ".tmp", F)
k = [r for r in rows if r["folder"] != "Junk"]; print("removed", sum(r["photos"] for r in k), "photos,", sum(r["videos"] for r in k), "videos,", round(sum(r["bytes"] for r in k) / 2**30, 1), "GB")

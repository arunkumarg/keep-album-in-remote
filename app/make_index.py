#!/usr/bin/env python3
"""KeepAlbumInRemote. Build the index the library reads. Only reads your photos.

  venv/bin/python make_index.py          stops if an index already exists
  venv/bin/python make_index.py --force  replaces it, keeping a copy

Expects  <root>/Pictures/<person>/<year>/<album>/...   (root is set in library.config.json)
Date order: inside the photo, then the file name, then last modified."""
import csv, json, os, re, shutil, sys, time
from PIL import Image
try:
    import pillow_heif; pillow_heif.register_heif_opener()
except ImportError: pass
H = os.path.dirname(os.path.abspath(__file__)); cfg = json.load(open(H + "/library.config.json")); B = os.path.expanduser(cfg["root"]).rstrip("/") + "/"; OUT = H + "/" + cfg.get("index", "master-index.csv")
PH = {".jpg", ".jpeg", ".heic", ".png", ".gif", ".webp", ".bmp", ".tif", ".tiff"}; VI = {".mov", ".mp4", ".m4v", ".3gp", ".avi", ".mts", ".vob", ".mkv", ".mpg", ".wmv"}
COLS = "current_path person year album folder file_name type size_bytes created last_modified last_opened date_inside_file best_date best_date_from move new_path reason first_location source last_synced cleaned_on".split()
T = lambda t: time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(t)); NOW = time.localtime().tm_year
def ok(y, m, d, h=0, i=0, s=0):
    try: time.strptime(f"{y}-{m}-{d} {h}:{i}:{s}", "%Y-%m-%d %H:%M:%S")
    except ValueError: return ""
    return f"{int(y):04}-{int(m):02}-{int(d):02} {int(h):02}:{int(i):02}:{int(s):02}" if 1990 <= int(y) <= NOW else ""
def inside(p):
    try:
        with Image.open(p) as im: e = im.getexif(); v = e.get_ifd(0x8769).get(36867) or e.get(306) or ""
        m = re.match(r"(\d{4}):(\d\d):(\d\d) (\d\d):(\d\d):(\d\d)", str(v)); return ok(*m.groups()) if m else ""
    except Exception: return ""
def named(n):
    m = re.search(r"(?<!\d)((?:19|20)\d\d)[-_.]?([01]\d)[-_.]?([0-3]\d)(?:[-_ T]+([0-2]\d)[-_.:]?([0-5]\d)[-_.:]?([0-5]\d))?(?!\d)", n); return ok(*(g or 0 for g in m.groups())) if m else ""
if not os.path.isdir(B + "Pictures"): sys.exit(f"No Pictures folder in {B}. Check root in library.config.json.")
if os.path.exists(OUT):
    if "--force" not in sys.argv: sys.exit("An index already exists. Use follow_moves.py for changes, or --force to replace it.")
    shutil.copy2(OUT, OUT + time.strftime(".%Y%m%d-%H%M%S"))
rows = []; skipped = 0
for d, ds, fs in os.walk(B + "Pictures"):
    ds.sort()
    for n in sorted(fs):
        if n.startswith("."): continue
        p = os.path.join(d, n); q = p[len(B):].split("/")
        if len(q) < 4 or not re.fullmatch(r"\d{4}", q[2]): skipped += 1; continue
        e = os.path.splitext(n)[1].lower(); k = "photo" if e in PH else "video" if e in VI else "other"; s = os.stat(p); i = inside(p) if k == "photo" else ""; f = "/".join(q[3:-1]); mod = T(s.st_mtime)
        best, src = next((x for x in ((i, "inside the file"), (named(n), "file name"), (mod, "last modified")) if x[0]))
        rows.append({**dict.fromkeys(COLS, ""), **dict(current_path="/".join(q), person=q[1], year=q[2], album=f or "Loose files", folder=f, file_name=n, type=k, size_bytes=s.st_size, created=T(getattr(s, "st_birthtime", s.st_mtime)), last_modified=mod, last_opened=T(s.st_atime), date_inside_file=i, best_date=best, best_date_from=src)})
        if len(rows) % 2000 == 0: print(f"{len(rows):,} files", flush=True)
with open(OUT + ".tmp", "w", newline="", encoding="utf-8-sig", errors="surrogateescape") as f: w = csv.DictWriter(f, COLS); w.writeheader(); w.writerows(rows)
os.replace(OUT + ".tmp", OUT); print(f"{len(rows):,} files in the index" + (f", {skipped:,} skipped because they aren't in a person/year folder" if skipped else ""))

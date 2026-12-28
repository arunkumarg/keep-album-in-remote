#!/usr/bin/env python3
"""KeepAlbumInRemote. Take photos out of phone-backup folders and put them in <person>/<year>/<album>, one level deep.

  venv/bin/python organize.py           reads the index, writes organize-plan.csv. Moves nothing.
  (open organize-plan.csv, change any name in the "album" column, or clear it to leave that folder alone)
  venv/bin/python organize.py --check   shows what would move
  venv/bin/python organize.py --go      moves the files, checks them all, updates the library
  venv/bin/python organize.py --undo    puts the last move back

Needs the index (make_index.py) with <root>/Pictures/<person>/<year>/... Files are only renamed on the same drive:
nothing is deleted or overwritten. Live Photos and edits stay with their photo. In library.config.json you can add
  "backup_folders": ["Old laptop"]   more folders to treat as backups (common phone names are known already)
  "long_albums":    ["Sam", "Food"]  albums that run for years, so they get no month in front
  "cities": "cities15000.txt"        optional city list from download.geonames.org, to name trips from the photos' GPS"""
import errno, collections as C, csv, datetime as D, json, math, os, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); X = os.path.expanduser; cfg = json.load(open(H + "/library.config.json")); B = X(cfg["root"]).rstrip("/") + "/"
IDX = H + "/" + cfg.get("index", "master-index.csv"); PLAN = H + "/organize-plan.csv"; LOG = H + "/organize-log.csv"; MAP = H + "/organize-moves.json"; E = dict(newline="", encoding="utf-8-sig", errors="surrogateescape")
BUSY = int(cfg.get("busy_day", 30)); HEAD = "person year from_folder group files first last album note".split()
MON = {m: i + 1 for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split())}
MW = re.compile(r"(?<![A-Za-z])(jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?|sept?(?:ember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)(?![a-z])", re.I)
MORE = {s.lower() for s in cfg.get("backup_folders", [])}; LONG = {s.lower() for s in cfg.get("long_albums", [])}
BOX = re.compile(r"back-?ups?\b|back-?ups?[_\d]|backup$|i-?phone|i-?pad|galaxy|oneplus|pixel ?\d|moto-?_? ?[a-z]?\d|motorola|^s\d\d( ?ultra| ?\+)?$|^dcim$|^camera( roll)?$|^whats ?app|^download", re.I)
LOOSE = re.compile(r"^(\(loose\)|dcim|\d{3}[A-Z_]{5}|camera([ _]roll)?|pictures?|photos?|images?|movies|videos?|downloads?|bluetooth|share-?it|files|line|messenger|twitter|instagram|facebook|cleanup|mix(ed)?|misc|new folder.*|round ?\d+|all[- ]backups?|screenshots?|youcam.*|photo ?grid|\..*|.*back-?up.*|whats ?app.*|sent|media)$", re.I)
FOLD = re.compile(r"^(videos?|photos?|movies|raw( images)?|originals?|\..*|\d{1,3})$", re.I); WA = re.compile(r"whats ?app|(?:IMG|VID)-\d{8}-WA\d+", re.I); SHOT = re.compile(r"screen ?-?_?(shot|recording)", re.I)

def rows():
    if not os.path.exists(IDX): sys.exit("Build the index first: make_index.py")
    return [r for r in csv.DictReader(open(IDX, **E)) if r["current_path"].startswith("Pictures/") and len(r["current_path"].split("/")) > 3 and re.fullmatch(r"\d{4}", r["year"])]
stem = lambda p: (os.path.dirname(p), re.sub(r"^IMG_E(?=\d)", "IMG_", os.path.splitext(os.path.basename(p))[0]))
FINE = re.compile(r"^(\d{4}-\d\d .+|WhatsApp|Screenshots|Undated)$")   # names this tool gives: never changed again
def isbox(top): return not FINE.match(top) and ( top.lower() in MORE or bool(BOX.search(top)))
def details(R):
    """Date, camera and place of loose photos, read once and kept in the cache folder. Nothing is sent anywhere."""
    from PIL import Image
    try: import pillow_heif; pillow_heif.register_heif_opener()
    except ImportError: pass
    os.makedirs(X(cfg["cache"]), exist_ok=True); f = X(cfg["cache"]) + "/photo-details.jsonl"; M = {}
    if os.path.exists(f):
        for l in open(f, encoding="utf-8"):
            try: o = json.loads(l); M[o["p"]] = o
            except ValueError: pass
    def read(p):
        o = {"p": p}
        try:
            with Image.open(B + p) as im:
                e = im.getexif(); o["wh"] = im.size; o["cam"] = str(e.get(272) or "")[:40]; o["d"] = str(e.get_ifd(0x8769).get(36867) or e.get(306) or "")[:19]; g = e.get_ifd(0x8825)
                if g.get(2) and g.get(4): dg = lambda t: float(t[0]) + float(t[1]) / 60 + float(t[2]) / 3600; o["g"] = [round(dg(g[2]) * (-1 if g.get(1) == "S" else 1), 4), round(dg(g[4]) * (-1 if g.get(3) == "W" else 1), 4)]
        except Exception as x: o["err"] = str(x)[:60]
        return o
    T = [r["current_path"] for r in R if r["type"] == "photo" and r["current_path"] not in M]
    if T: print(f"Reading date, camera and place from {len(T):,} loose photos. You can stop and start again.", flush=True)
    with open(f, "a", encoding="utf-8") as o, ThreadPoolExecutor(3) as ex:
        for i, d in enumerate(ex.map(read, T), 1):
            o.write(json.dumps(d) + "\n"); M[d["p"]] = d
            if i % 1000 == 0: o.flush(); print(f"  {i:,}", flush=True)
    return M
def places():
    f = X(cfg.get("cities", "") or ""); f = f if os.path.isabs(f) else H + "/" + f; G = C.defaultdict(list); mem = {}
    if not cfg.get("cities") or not os.path.exists(f): return lambda g: ""
    for l in open(f, encoding="utf-8"): a = l.split("\t"); t = (float(a[4]), float(a[5]), a[1]); G[(math.floor(t[0]), math.floor(t[1]))].append(t)
    def city(g):
        k = (round(g[0], 2), round(g[1], 2))
        if k not in mem:
            far = lambda t: math.hypot(t[0] - k[0], (t[1] - k[1]) * math.cos(math.radians(k[0]))) * 111
            b = min((t for i in (-1, 0, 1) for j in (-1, 0, 1) for t in G[(math.floor(k[0]) + i, math.floor(k[1]) + j)]), key=far, default=None); mem[k] = b[2] if b and far(b) < 40 else ""
        return mem[k]
    return city
def tidy(y, folder, days):
    """'S23/2025 March Goa' -> '2025-03 Goa'. Keeps the owner's words and moves only the date to the front."""
    q = folder.split("/")
    if FINE.match(folder): return folder
    if len(q) > 1 and isbox(q[0]): q = q[1:]
    while len(q) > 1 and LOOSE.match(q[0]): q = q[1:]
    while len(q) > 1 and FOLD.match(q[-1]): q = q[:-1]
    s = n = " - ".join(x.strip() for x in q); n = re.sub(rf"(?<!\d){y}(?!\d)", "", n); mm = None; m = MW.search(n)
    if m and not re.match(r"[ _-]?\d", n[m.end():]): mm = MON[m[1][:3].lower()]; n = n[:m.start()] + " " + n[m.end():]
    n = re.sub(r"\s{2,}", " ", n.replace("_", " ")).strip(" -&,") or s
    if n.lower() in LONG: return n
    c = C.Counter(d[:7] for d in days if d[:4] == y).most_common(1)
    if mm is None and c and c[0][1] >= .7 * len(days): mm = int(c[0][0][5:])
    return (f"{y}-{mm:02d} " if mm else "") + n
def group(R):
    """Every file gets a row of the plan: (person, year, from_folder, group). Same answer every time for the same index."""
    F = C.defaultdict(list); K = {}; loose = []
    for r in R: F[(r["person"], r["year"], "/".join(r["current_path"].split("/")[3:-1]) or "(loose)")].append(r)
    for k, v in F.items():
        q = k[2].split("/")
        if k[2] == "(loose)" or isbox(q[0]) and all(LOOSE.match(x) for x in q[1:]): loose += v
        else:
            for r in v: K[r["current_path"]] = k + ("album",)
    M = details(loose) if loose else {}; day = {}; pair = {}; burst = C.Counter()
    def taken(p):
        d = (M.get(p, {}).get("d") or "")[:10].replace(":", "-")
        try: return D.date.fromisoformat(d).isoformat() if "1990" <= d <= D.date.today().isoformat() else ""
        except ValueError: return ""
    for r in loose:
        if taken(r["current_path"]): pair.setdefault(stem(r["current_path"]), taken(r["current_path"]))
    copied = lambda r: r["best_date_from"] == "last modified" and not pair.get(stem(r["current_path"]))
    for r in loose:   # nobody takes 60 photos in a minute: that date is when the files were copied
        burst[(r["person"], r["last_modified"][:16])] += 1
    wrong = {(w, m[:10]) for (w, m), n in burst.items() if n >= 60}
    G = C.defaultdict(list)
    for r in loose:
        p = r["current_path"]; m = M.get(p, {}); a = pair.get(stem(p)); day[p] = "" if copied(r) and (r["person"], r["best_date"][:10]) in wrong else a or r["best_date"][:10]; box = p.split("/")[3] if p.count("/") > 3 else "(loose)"
        small = r["type"] == "photo" and p.lower().endswith((".jpg", ".jpeg")) and m.get("wh") and not m.get("cam") and not m.get("g") and max(m["wh"]) <= 1600
        g = "whatsapp" if WA.search(p) else "screenshots" if SHOT.search(p) or p.lower().endswith(".png") and m.get("wh") and not m.get("cam") else "whatsapp?" if small and not a else ""
        k = (r["person"], r["year"], box)
        if g or not day[p]: K[p] = k + (g or "undated",)
        else: G[r["person"]].append((day[p], p, k))
    for v in G.values():   # runs of busy days are events, the rest is Everyday
        n = C.Counter(d for d, _, _ in v); run = {}; last = None
        for d in sorted(d for d in n if n[d] >= BUSY and d):
            run[d] = run[last] if last and (D.date.fromisoformat(d) - D.date.fromisoformat(last)).days == 1 else [d]
            if run[d][-1] != d: run[d].append(d)
            last = d
        for d, p, k in v: K[p] = k + ((f"days {run[d][0]}..{run[d][-1]}") if d in run else "month " + d[:7],)
    return K, M, day
def plan():
    R = rows(); K, M, day = group(R); by = {r["current_path"]: r for r in R}; city = places(); V = C.defaultdict(list); home = C.defaultdict(C.Counter); out = []
    for p, k in K.items():
        V[k].append(p); g = M.get(p, {}).get("g")
        if g and k[3].startswith("month") and city(g): home[(k[0], day[p][:7])][city(g)] += 1; home[k[0]][city(g)] += 1   # home = where the quiet days are
    for k, v in sorted(V.items()):
        d = sorted((day[p] if p in day else by[p]["best_date"])[:10] for p in v); w, y, f, g = k; note = ""
        if g == "album": name = tidy(y, f, d)
        elif g.startswith("whatsapp"): name = "WhatsApp"; note = "a guess: small pictures without camera details" if g[-1] == "?" else ""
        elif g == "screenshots": name = "Screenshots"
        elif g == "undated": name = "Undated"; note = "no real date: the files only show when they were copied"
        elif g.startswith("month"): name = g[6:] + " Everyday"
        else:
            c = C.Counter(city(M[p]["g"]) for p in v if M.get(p, {}).get("g")); c.pop("", None); top = c.most_common(1); usual = home[(w, g[5:12])].most_common(1) or home[w].most_common(1); a, b = g[5:].split("..")
            away = top and usual and top[0][0] != usual[0][0]; name = f"{a[:7]} {top[0][0]}" if away else a[:7] + " Everyday"
            note = f"busy {'day' if a == b else 'days'}" + (f" in {top[0][0]}" if top else "") + ("" if away else ": give it a name if it was an event")
        same = g == "album" and name == f
        out.append(dict(zip(HEAD, (w, y, f, g, len(v), d[0], d[-1], "" if same else name, "already fine" if same else note))))
    if os.path.exists(PLAN): os.replace(PLAN, PLAN + time.strftime(".%Y%m%d-%H%M%S"))
    with open(PLAN, "w", **E) as f: w = csv.DictWriter(f, HEAD); w.writeheader(); w.writerows(out)
    print(f"{len(out)} groups, {sum(o['files'] for o in out if o['album']):,} files to move.\nOpen {PLAN}, change any name in the album column, then run: organize.py --check")
def moves():
    if not os.path.exists(PLAN): sys.exit("Make the plan first: organize.py")
    A = {}
    for r in csv.DictReader(open(PLAN, **E)):
        n = re.sub(r"\s+", " ", (r["album"] or "").replace("/", "-").replace(":", "-")).strip(" .")
        if n: y = re.match(r"(?:month|days) (\d{4})", r["group"]); A[(r["person"], r["year"], r["from_folder"], r["group"])] = f"Pictures/{r['person']}/{y[1] if y else r['year']}/{n}"   # loose photos go to the year they were taken
    R = rows(); K, _, _ = group(R); lost = set(A) - set(K.values())
    if lost: sys.exit(f"{len(lost)} rows of the plan no longer match your photos, such as {sorted(lost)[0]}. Make a new plan.")
    to = {p: A[k] for p, k in K.items() if k in A and os.path.dirname(p) != A[k]}; S = C.defaultdict(list); used = C.defaultdict(set); L = []; spell = {}
    for p in sorted(to): S[stem(p)].append(p)
    for d in set(to.values()):
        spell.setdefault(d.lower(), d)
        if os.path.isdir(B + d): used[d.lower()] |= {n.lower() for n in os.listdir(B + d) if f"{d}/{n}" not in to}
    for (_, s), v in sorted(S.items()):   # a photo, its clip and its edit move together and keep matching names
        d = spell[to[min(v, key=lambda p: (not p.lower().endswith((".heic", ".jpg", ".jpeg", ".png")), p))].lower()]; i = 1
        while True:
            q = [(x + (f"_{i}" if i > 1 else "") + e).lower() for x, e in (os.path.splitext(os.path.basename(p)) for p in v)]
            if not used[d.lower()] & set(q) and not used[d.lower()] & {"stem:" + os.path.splitext(x)[0] for x in q}: break
            i += 1
        used[d.lower()] |= set(q) | {"stem:" + os.path.splitext(x)[0] for x in q}
        for p in v: x, e = os.path.splitext(os.path.basename(p)); L.append((p, f"{d}/{x}{f'_{i}' if i > 1 else ''}{e}"))
    L = [x for x in L if x[0] != x[1]]
    assert len({b.lower() for _, b in L}) == len(L) == len({a for a, _ in L}), "two files would get the same name"
    return L
def put(a, b):
    """Give the file its new name first, and drop the old name only after that worked. A plain rename once lost a photo on a Windows-format drive."""
    try: os.link(a, b)
    except FileExistsError: raise
    except OSError as e:
        if e.errno not in (errno.ENOTSUP, errno.EPERM, errno.ENOSYS, errno.EOPNOTSUPP): raise
        if os.path.exists(b): raise FileExistsError(b)
        os.rename(a, b); return   # drives such as exFAT can't hold two names for one file
    if os.path.getsize(b) != os.path.getsize(a): sys.exit(f"Stopped: {b} doesn't match {a}. Both are kept.")
    os.unlink(a)
def run(L, undo=False):
    miss = [a for a, _ in L if not os.path.exists(B + a)]; full = [b for a, b in L if os.path.exists(B + b) and a.lower() != b.lower()]
    if miss or full: sys.exit(f"Stopped, nothing moved. Missing: {len(miss)} {miss[:2]}  Already there: {len(full)} {full[:2]}")
    size = {b: os.path.getsize(B + a) for a, b in L}; json.dump(dict(L), open(MAP, "w")); t = time.time()
    if not undo and os.path.exists(LOG): os.replace(LOG, LOG + time.strftime(".%Y%m%d-%H%M%S"))
    with open(LOG if not undo else LOG + ".undo", "w", newline="", encoding="utf-8", errors="surrogateescape") as f:
        w = csv.writer(f); skip = []
        for i, (a, b) in enumerate(L, 1):
            os.makedirs(os.path.dirname(B + b), exist_ok=True)
            try: put(B + a, B + b); w.writerow((a, b)); f.flush()
            except OSError as e:
                skip.append((a, b)); print(f"  Couldn't move {a}: {e.strerror}")
                if not os.path.exists(B + a) or len(skip) > 25: print("  Stopping here. Check the drive."); skip += L[i:]; break
            if i % 1000 == 0: print(f"  {i:,} of {len(L):,}", flush=True)
    gone = {b for _, b in skip}; size = {b: n for b, n in size.items() if b not in gone}; json.dump({a: b for a, b in L if b not in gone}, open(MAP, "w"))
    bad = [b for b in size if not os.path.exists(B + b) or os.path.getsize(B + b) != size[b]]
    for d in sorted({os.path.dirname(a) for a, _ in L}, key=len, reverse=True):   # old folders go only when they're empty
        while d.count("/") > 2:
            left = [n for n in (os.listdir(B + d) if os.path.isdir(B + d) else ["gone"]) if n != ".DS_Store"]
            if left: break
            if os.path.exists(B + d + "/.DS_Store"): os.remove(B + d + "/.DS_Store")
            os.rmdir(B + d); d = os.path.dirname(d)
    print(f"Moved {len(size):,} files in {time.time() - t:.0f}s. Not moved: {len(skip)}. Problems: {len(bad)} {bad[:3]}")
    if bad: sys.exit("Please check those files before going on.")
    sys.exit(subprocess.run([sys.executable, H + "/follow_moves.py", "--map", MAP, "--go"]).returncode)
if __name__ == "__main__":
    if not os.path.isdir(B + "Pictures"): sys.exit("The drive isn't connected, or root in library.config.json is wrong.")
    if "--undo" in sys.argv:
        if not os.path.exists(LOG): sys.exit("Nothing to undo.")
        U = [(b, a) for a, b in csv.reader(open(LOG, newline="", encoding="utf-8", errors="surrogateescape")) if os.path.exists(B + b)]; os.replace(LOG, LOG + ".undone"); run(U, True)
    elif "--check" in sys.argv or "--go" in sys.argv:
        L = moves(); T = C.Counter(os.path.dirname(b) for _, b in L); print(f"{len(L):,} files into {len(T):,} albums, {sum(os.path.basename(a) != os.path.basename(b) for a, b in L):,} renamed because the name was taken")
        if "--go" in sys.argv and L: run(L)
        print(*[f"  {n:6,}  {d[9:]}" for d, n in sorted(T.items())], sep="\n")
    else: plan()

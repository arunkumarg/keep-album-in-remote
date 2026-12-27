#!/usr/bin/env python3
"""KeepAlbumInRemote. Star ratings, neighbour duplicates, best of each moment and the review lists, in one command.

  venv/bin/python rate.py          only new or changed photos are checked, so running it again is quick
  venv/bin/python rate.py --all    check every photo again

Needs macOS 15 and the Swift tools (xcode-select --install). Only reads your photos, on this Mac.
Writes ratings.json, neighbours.json, moments.json and lists.json. Safe to stop: finished photos are remembered."""
import bisect, collections as C, csv, datetime as D, json, os, re, shutil, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); cfg = json.load(open(H + "/library.config.json")); X = os.path.expanduser
B = X(cfg["root"]).rstrip("/") + "/"; W = os.path.join(X(cfg["cache"]), "checks"); os.makedirs(W, exist_ok=True); ENC = dict(encoding="utf-8", errors="surrogateescape")
RATED, ALIKE = W + "/rated.jsonl", W + "/alike.json"

def tool(name):
    """Compiles a program from vision/ the first time, or after it changes."""
    src, out = f"{H}/vision/{name}.swift", f"{W}/{name}"
    if not os.path.exists(out) or os.path.getmtime(out) < os.path.getmtime(src):
        print("Preparing", name, flush=True)
        if subprocess.run(["swiftc", "-O", src, "-o", out + ".new"]).returncode: sys.exit("Couldn't prepare the photo checks. Run: xcode-select --install")
        os.replace(out + ".new", out)
    return out

def stream(name, lines, each):
    """Runs a program on a list and hands over its results as they come."""
    exe = tool(name)
    with tempfile.NamedTemporaryFile("w", suffix=".txt", dir=W, **ENC) as f:
        f.write("\n".join(lines) + "\n"); f.flush()
        with subprocess.Popen([exe, f.name], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, **ENC) as p:
            for l in p.stdout: each(l.rstrip("\n"))
        if p.returncode: sys.exit(f"{name} stopped early. Run this again to carry on.")

def when(r):
    m = re.search(r"((?:19|20)\d{6})_(\d{6})(?!\d{6})", r["file_name"]); s = re.sub(r"\D", "", m[1] + m[2] if m else r["date_inside_file"] or "")[:14]
    try: return D.datetime.strptime(s, "%Y%m%d%H%M%S").timestamp()
    except ValueError: return None

if not os.path.isdir(B + "Pictures"): sys.exit(f"{B}Pictures isn't there. Is the drive connected?")
if not shutil.which("swiftc"): sys.exit("The Swift tools are missing. Run: xcode-select --install")
with open(os.path.join(H, cfg.get("index", "master-index.csv")), newline="", encoding="utf-8-sig", errors="surrogateescape") as f: rows = {r["current_path"]: r for r in csv.DictReader(f) if r["type"] == "photo"}
stamp = lambda p: [int(rows[p]["size_bytes"]), rows[p]["last_modified"]]
if "--all" in sys.argv:
    for f in (RATED, ALIKE):
        if os.path.exists(f): os.remove(f)

# 1. Look and faces
Q = {}
if os.path.exists(RATED):
    for l in open(RATED, **ENC):
        try: x = json.loads(l)
        except ValueError: continue  # a line cut short when it was stopped
        if x["p"] in rows and x["stamp"] == stamp(x["p"]): Q[x["p"]] = x
todo = [p for p in sorted(rows) if p not in Q and os.path.exists(B + p)]; print(f"{len(rows):,} photos, {len(todo):,} to check", flush=True)
if todo:
    with open(RATED, "a", **ENC) as out:
        def got(l):
            x = json.loads(l); x["p"] = os.fsdecode(x["p"].encode("utf-8", "surrogateescape"))[len(B):]
            if x["p"] not in rows: return
            x["stamp"] = stamp(x["p"]); Q[x["p"]] = x; out.write(json.dumps(x) + "\n"); out.flush(); got.n += 1
            if got.n % 500 == 0: print(f"  {got.n:,} of {len(todo):,}", flush=True)
        got.n = 0; stream("photo_quality", [B + p for p in todo], got)
good = {p: x for p, x in Q.items() if "err" not in x}

# 2. Photos in the same folder, each within 60 seconds of the one before
runs, F = [], C.defaultdict(list)
for p in good:
    t = when(rows[p])
    if t: F[os.path.dirname(p)].append((t, p))
for L in F.values():
    L.sort(); cur = [L[0]]
    for x in L[1:]:
        if x[0] - cur[-1][0] > 60: runs.append(cur); cur = []
        cur.append(x)
    runs.append(cur)
runs = [r for r in runs if len(r) > 1]; key = lambda r: json.dumps([[p, stamp(p)] for _, p in r])
old = json.load(open(ALIKE)) if os.path.exists(ALIKE) else {}; near = {key(r): old[key(r)] for r in runs if key(r) in old}; new = [r for r in runs if key(r) not in near]
if new:
    print(f"Comparing {sum(map(len, new)):,} photos taken close together", flush=True); part = C.defaultdict(list)
    def pair(l):
        k, a, b, d = l.split("\t")
        if a == "done": near[key(new[int(k)])] = part.pop(k, [])
        else: part[k].append([int(a), int(b), float(d)])
    stream("similar_photos", [f"{i}\t{int(t)}\t{B}{p}" for i, r in enumerate(new) for t, p in r], pair)
    json.dump(near, open(ALIKE + ".tmp", "w")); os.replace(ALIKE + ".tmp", ALIKE)

def groups(limit):
    for r in runs:
        E = {(a, b): d for a, b, d in near.get(key(r), [])}; G = []
        for i, (t, _) in enumerate(r):  # a photo joins a group only if it is like most of its latest members
            for g in reversed(G[-3:]):
                k = [E.get((j, i), 9) for j in g[-3:]]
                if t - r[g[0]][0] <= 180 and sum(d <= limit for d in k) * 2 > len(k): g.append(i); break
            else: G.append([i])
        yield from ([r[i][1] for i in g] for g in G if len(g) > 1)

def rank(g):
    """Best first: clear faces turned to the camera, then the overall look."""
    big = max([f["a"] for p in g for f in good[p]["faces"]] or [0]); F = {p: sorted((f for f in good[p]["faces"] if f["a"] > max(.002, big * .12)), key=lambda f: -f["a"]) for p in g}; n = max(map(len, F.values())); area = max(sum(f["a"] for f in F[p][:4]) for p in g) or 1; S = {}
    for p in g:
        f = F[p][:4]; s = .8 * good[p]["score"]
        if n: s += .45 * len(f) / min(n, 4) + 1.6 * sum(max(0, i["q"]) for i in f) / len(f) - .25 * sum(min(1.2, abs(i["yaw"])) for i in f) / len(f) + .25 * sum(i["a"] for i in f) / area if f else -.3
        S[p] = s
    r = sorted(g, key=lambda p: -S[p]); return dict(p=r, gap=round(S[r[0]] - S[r[1]], 2), faces=n)

# 3. Results for the library
def save(name, x):
    if os.path.exists(f"{H}/{name}"): shutil.copy2(f"{H}/{name}", f"{H}/{name}.previous")  # the last results, in case you want them back
    json.dump(x, open(f"{H}/{name}.tmp", "w")); os.replace(f"{H}/{name}.tmp", f"{H}/{name}")
order = sorted(x["score"] for x in good.values()); weak, look, paper = [], [], []
for p, x in sorted(good.items(), key=lambda i: i[1]["score"]):
    s, face = x["score"], max([f["q"] for f in x["faces"]] or [0])
    if x["util"] and s > -.2: paper.append(p)
    elif s < -.35 and face < .35: weak.append(p)
    elif s < 0: look.append(p)
save("ratings.json", {p: round(100 * bisect.bisect_left(order, x["score"]) / len(order)) for p, x in good.items()})
N, M = [rank(g) for g in groups(.3)], [rank(g) for g in groups(.55)]; save("neighbours.json", N); save("moments.json", M)
f = H + "/lists.json"; lists = json.load(open(f)) if os.path.exists(f) else {}; lists.update({"Weakest photos": weak, "Worth a look": look, "Papers and objects": paper}); save("lists.json", lists)
os.utime(os.path.join(H, cfg.get("index", "master-index.csv")))  # an open library reloads
print(f"Rated {len(good):,} photos" + (f", {len(Q) - len(good):,} couldn't be read" if len(Q) > len(good) else ""))
print(f"Neighbour duplicates: {len(N):,} groups. Best of each moment: {len(M):,}. Weakest: {len(weak):,}. Worth a look: {len(look):,}. Papers and objects: {len(paper):,}.")

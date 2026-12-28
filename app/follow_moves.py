#!/usr/bin/env python3
"""KeepAlbumInRemote. After you move or delete files yourself, bring the index, stars, groups and previews up to date.
Only reads the photos.   python3 follow_moves.py   (add --go to save the changes, --map moves.json to give exact old and new paths)"""
import collections as C, csv, json, os, shutil, sys, time
H = os.path.dirname(os.path.abspath(__file__)); X = os.path.expanduser; cfg = json.load(open(H + "/library.config.json")); B = X(cfg["root"]).rstrip("/") + "/"
E = dict(newline="", encoding="utf-8-sig", errors="surrogateescape"); GO = "--go" in sys.argv; idx = H + "/" + cfg.get("index", "master-index.csv")
if not os.path.isdir(B + "Pictures"): sys.exit("The drive isn't connected.")
R = list(csv.DictReader(open(idx, **E))); by = {r["current_path"]: r for r in R if r["current_path"].startswith("Pictures/")}; now = {}
def walk(d):
    for e in os.scandir(d):
        if e.name.startswith("._") or e.name == ".DS_Store": continue
        if e.is_dir(follow_symlinks=False): walk(e.path)
        else: s = e.stat(); now[e.path[len(B):]] = (s.st_size, int(s.st_mtime))
walk(B + "Pictures")
when = lambda r: int(time.mktime(time.strptime(r["last_modified"], "%Y-%m-%d %H:%M:%S")))
key = lambda p, s: (os.path.basename(p), s); new = C.defaultdict(list); gone = [p for p in by if p not in now]; old = C.Counter(key(p, int(by[p]["size_bytes"])) for p in gone)
for p in now:
    if p not in by: new[key(p, now[p][0])].append(p)
M = {}; unsure = []; known = json.load(open(sys.argv[sys.argv.index("--map") + 1])) if "--map" in sys.argv else {}   # exact old -> new paths, if you have them
for p in gone:
    if known.get(p) in now: M[p] = known[p]; continue
    k = key(p, int(by[p]["size_bytes"])); q = new.get(k, [])
    if len(q) == 1 and old[k] == 1 and abs(now[q[0]][1] - when(by[p])) < 3: M[p] = q[0]
    elif q: unsure.append((p, q))
lost = [p for p in gone if p not in M and p not in {u[0] for u in unsure}]; extra = sorted(set(now) - set(by) - set(M.values()) - {x for u in unsure for x in u[1]})
print(f"moved {len(M)}, removed {len(lost)}, new files not in the index {len(extra)}, unsure {len(unsure)}"); print(*[f"  removed: {p}" for p in lost[:20]] + [f"  new: {p}" for p in extra[:20]] + [f"  unsure: {u}" for u in unsure[:10]], sep="\n")
if not GO: sys.exit("Nothing saved. Add --go to save.")
if unsure: sys.exit("Stopped: some moves are unclear.")
bk = X(cfg["cache"]) + "/before-moves-" + time.strftime("%Y%m%d-%H%M%S") + f"-{time.time_ns() % 1000000}"; os.makedirs(bk)
def put(f, o): json.dump(o, open(f + ".tmp", "w")); os.replace(f + ".tmp", f)
def table(f, R): w = csv.DictWriter(o := open(f + ".tmp", "w", **E), list(R[0])); w.writeheader(); w.writerows(R); o.close(); os.replace(f + ".tmp", f)
m = lambda p: M.get(p, p); L = set(lost); album = {(r["person"], r["year"], r["folder"]): r["album"] for r in R if r["current_path"] not in M}
for n, ch in {"ratings.json": lambda d: {m(p): v for p, v in d.items() if p not in L}, "marks.json": lambda d: {m(p): v for p, v in d.items() if p not in L}, "lists.json": lambda d: {k: [m(p) for p in v if p not in L] for k, v in d.items()},
              "moments.json": lambda d: [dict(g, p=[m(p) for p in g["p"] if p not in L]) for g in d], "neighbours.json": lambda d: [dict(g, p=[m(p) for p in g["p"] if p not in L]) for g in d]}.items():
    f = H + "/" + n
    if os.path.exists(f): shutil.copy2(f, bk); put(f, ch(json.load(open(f))))
f = X(cfg.get("previews", ""))
if os.path.exists(f): shutil.copy2(f, bk); put(f, {k: [m(v[0])] + v[1:] for k, v in json.load(open(f)).items()})
f = H + "/synced-files.csv"
if os.path.exists(f):
    shutil.copy2(f, bk); S = list(csv.DictReader(open(f, **E)))
    for r in S:
        if r["now_at"] in L: r["status"], r["now_at"] = "removed", ""
        else: r["now_at"] = m(r["now_at"])
    table(f, S)
shutil.copy2(idx, bk); K = []
for r in R:
    p = r["current_path"]
    if p in L: continue
    if p in M:
        q = M[p].split("/"); fo = "/".join(q[3:-1]); r.update(current_path=M[p], person=q[1], year=q[2], folder=fo, file_name=q[-1]); r["album"] = album.get((q[1], q[2], fo), fo)
    K.append(r)
table(idx, K); print("saved. index rows", len(K))

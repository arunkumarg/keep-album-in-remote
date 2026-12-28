#!/usr/bin/env python3
"""KeepAlbumInRemote. Browse your photo library in Chrome: timeline, people, albums, search, favourites and clean-up marks.

  python3 -m venv venv && venv/bin/pip install pillow pillow-heif
  venv/bin/python library.py            settings are in library.config.json

Runs only on this computer. It never changes, moves or deletes a photo; your marks are saved in marks.json.
"""
import bisect, collections, csv, datetime, hashlib, io, json, mimetypes, os, random, re, secrets, subprocess, sys, tempfile, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse
from PIL import Image, ImageOps
try:
    import pillow_heif; pillow_heif.register_heif_opener()
except ImportError: pass

HERE = os.path.dirname(os.path.abspath(__file__)); KEY = secrets.token_urlsafe(18); LOCK = threading.RLock()
try: VERSION = open(os.path.join(HERE, "VERSION"), encoding="utf-8").read().strip()
except OSError: VERSION = ""
CFG = json.load(open(os.path.join(HERE, "library.config.json"))); X = os.path.expanduser
ROOT, INDEX, CACHE = X(CFG["root"]), os.path.join(HERE, CFG.get("index", "master-index.csv")), X(CFG["cache"]); PORT = CFG.get("port", 8766)
MARKS, PICKS = os.path.join(HERE, "marks.json"), os.path.join(HERE, "moment-choices.json"); BIG, FILM = threading.Semaphore(3), threading.Semaphore(1)
os.makedirs(CACHE, exist_ok=True); D = {"t": 0}; SEEN = collections.OrderedDict()
read = lambda f, d: json.load(open(f)) if os.path.exists(f) else d
marks, picks = read(MARKS, {}), read(PICKS, {})
tid = lambda p: hashlib.sha1(p.encode("utf-8", "surrogateescape")).hexdigest()[:20]
text = lambda s: s.encode("utf-8", "surrogateescape").decode("utf-8", "replace")

# Half stars by place in this library: the weakest 3% get 0.5, the middle fifth 3, the best 4% get 5
CUTS = [3, 8, 15, 25, 40, 60, 75, 88, 96]
stars = lambda r: None if r is None else (bisect.bisect_right(CUTS, r) + 1) / 2

def load():
    t = os.path.getmtime(INDEX)
    with LOCK:
        if D["t"] == t: return
        L = []
        with open(INDEX, newline="", encoding="utf-8-sig", errors="surrogateescape") as f:
            for r in csv.DictReader(f):
                if r["type"] not in ("photo", "video") or r["person"] in CFG.get("hide", []): continue
                p = r["current_path"]
                L.append(dict(id=tid(p), p=p, w=r["person"], y=r["year"], a=text(r["album"]), n=text(r["file_name"]), v=r["type"] == "video", b=int(r["size_bytes"]), d=r["best_date"], s=r["best_date_from"], f=text(r["folder"]), sy=r.get("last_synced", "")))
        L.sort(key=lambda x: (x["d"], x["n"]), reverse=True); rate = read(os.path.join(HERE, "ratings.json"), {})
        for x in L: x["k"] = rate.get(x["p"]); x["r"] = stars(x["k"])
        for x in L: x["q"] = " ".join((x["w"], x["y"], x["f"], x["n"], x["d"][:10])).lower()
        prev = {}
        if CFG.get("previews") and os.path.exists(X(CFG["previews"])): prev = {v[0]: k for k, v in json.load(open(X(CFG["previews"]))).items()}
        by = {x["p"]: x for x in L}
        def sets(f):
            G = []
            for g in read(os.path.join(HERE, f), []):
                k = [by[p] for p in g["p"] if p in by]
                if len(k) > 1: G.append(dict(id=tid("\n".join(sorted(x["p"] for x in k))), x=k, gap=g["gap"]))
            return sorted(G, key=lambda g: g["x"][0]["d"], reverse=True)
        G = sets("moments.json"); D.update(N=sets("neighbours.json"), t=t, L=L, id={x["id"]: x for x in L}, prev=prev, G=G, lists={n: sorted((by[p] for p in v if p in by), key=lambda x: (x["d"], x["n"]), reverse=True) for n, v in read(os.path.join(HERE, "lists.json"), {}).items()}); SEEN.clear()

def pick(q):
    load(); g = lambda k: q.get(k, [""])[0]; key = tuple(g(k) for k in ("w", "y", "a", "t", "m", "day", "q", "o", "l")); w, y, a, t, m, day, s, order, name = key; words = s.lower().split()
    run = g("run") if m or name else "all"; key += (run,)  # a list stays as it was opened, so marking items doesn't shift the rest
    with LOCK:
        if run and key in SEEN: return SEEN[key]
        R = [x for x in (D["lists"].get(name, []) if name else D["L"]) if (not name or m or marks.get(x["p"]) != "remove") and (not w or x["w"] == w) and (not y or x["y"] == y) and (not a or x["a"] == a) and (not t or x["v"] == (t == "video")) and (not m or marks.get(x["p"]) == m) and (not day or x["d"][5:10] == day) and all(i in x["q"] for i in words)]
        if order: R = sorted((x for x in R if x["r"] is not None), key=lambda x: x["k"], reverse=order == "high")
        if run:
            SEEN[key] = R
            if len(SEEN) > 12: SEEN.popitem(last=False)
        return R

slim = lambda x: [x["id"], int(x["v"]), x["d"], x["n"], marks.get(x["p"], ""), x["r"]]

def slides(q, today=None):
    """What a slideshow plays: the photos that are open in the library, minus anything marked Don't want."""
    g = lambda k: q.get(k, [""])[0]; R = pick(q); today = today or datetime.date.today()
    if not g("m"): R = [x for x in R if marks.get(x["p"]) != "remove"]
    if g("kind"): R = [x for x in R if x["v"] == (g("kind") == "video")]
    if g("stars"): R = [x for x in R if x["r"] is not None and x["r"] >= float(g("stars"))]
    if g("clean") and not (g("a") or g("l") or g("m") or g("q")):  # something opened on purpose is played as it is
        papers = {x["id"] for x in D["lists"].get("Papers and objects", [])}
        R = [x for x in R if x["id"] not in papers and not re.search("screenshot|whatsapp", x["q"])]
    if g("week"):
        near = {(today + datetime.timedelta(n)).strftime("%m-%d") for n in range(-3, 4)}
        R = [x for x in R if x["d"][5:10] in near and x["d"][:4] < str(today.year) and x["s"] != "last modified"]
    n, at = max(0, min(500, int(g("n") or 0))), max(0, int(g("at") or 0))
    S = random.sample(R, min(n, len(R))) if g("shuffle") else R[at:at + n]
    kind = lambda x: "video" if x["v"] else "gif" if x["n"].lower().endswith((".gif", ".webp")) else "photo"
    return dict(total=len(R), items=[dict(id=x["id"], kind=kind(x), album=x["a"].split("/")[-1], who=x["w"], date="" if x["s"] == "last modified" else x["d"][:10], year=x["y"]) for x in S])

MUSIC = [os.path.join(HERE, "music-small"), os.path.join(HERE, "assets", "music")]  # the later folder wins
def songs():
    """The slideshow's music, one folder per album: your songs in assets/music, or the small copy of any song that isn't there."""
    S = {}
    for m in MUSIC:
        for b in sorted(os.listdir(m)) if os.path.isdir(m) else []:
            d = os.path.join(m, b)
            for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
                n, e = os.path.splitext(f)
                if not f.startswith(".") and e.lower() in (".mp3", ".m4a", ".ogg"): S[(b, n)] = dict(p=os.path.join(d, f), b=text(b), n=text(n))
    return {tid(v["p"]): v for _, v in sorted(S.items())}

def small(x):
    """A preview for the grid. Uses one that exists, otherwise makes and keeps it."""
    p = D["prev"].get(x["p"])
    if p and os.path.exists(p): return p
    out = os.path.join(CACHE, x["id"][:2], x["id"] + ".jpg")
    if os.path.exists(out): return out
    src = os.path.join(ROOT, x["p"]); os.makedirs(os.path.dirname(out), exist_ok=True)
    with (FILM if x["v"] else BIG):
        if os.path.exists(out): return out
        if x["v"]:
            with tempfile.TemporaryDirectory() as t:
                subprocess.run(["qlmanage", "-t", "-s", "480", "-o", t, src], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=25)
                f = os.listdir(t)
                if not f: raise OSError("no preview")
                im = Image.open(os.path.join(t, f[0])); im.load()
        else: im = Image.open(src); im.draft("RGB", (600, 600)); im = ImageOps.exif_transpose(im)
        im.thumbnail((360, 360)); im.convert("RGB").save(out + ".part", "JPEG", quality=82); os.replace(out + ".part", out)
    return out

def lines(f):
    try:
        with open(X(f), "rb") as h: return sum(b.count(b"\n") for b in iter(lambda: h.read(1 << 20), b""))
    except OSError: return 0

class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(self, *a): pass
    def out(self, code, body, kind="application/json", cache=False, extra=()):
        if not isinstance(body, bytes): body = json.dumps(body).encode()
        self.send_response(code); self.send_header("Content-Type", kind); self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "private, max-age=86400" if cache else "no-store"); self.send_header("X-Content-Type-Options", "nosniff")
        for k, v in extra: self.send_header(k, v)
        self.end_headers(); self.wfile.write(body)
    def ok(self, q):  # only this page, on this computer, with this run's key
        return self.headers.get("Host") in (f"127.0.0.1:{PORT}", f"localhost:{PORT}") and secrets.compare_digest(q.get("k", [self.headers.get("X-Key", "")])[0].encode(), KEY.encode())
    def film(self, path):
        n = os.path.getsize(path); m = re.match(r"bytes=(\d*)-(\d*)$", self.headers.get("Range", "")); a, b = 0, n - 1
        if m and (m[1] or m[2]): a, b = (int(m[1]), min(int(m[2] or n - 1), n - 1)) if m[1] else (max(0, n - int(m[2])), n - 1)
        if a > b: return self.out(416, b"", extra=[("Content-Range", f"bytes */{n}")])
        self.send_response(206 if m else 200); kind = "video/mp4" if path.lower().endswith((".mov", ".mp4", ".m4v")) else "audio/mp4" if path.lower().endswith(".m4a") else mimetypes.guess_type(path)[0] or "application/octet-stream"
        for k, v in (("Content-Type", kind), ("Accept-Ranges", "bytes"), ("Content-Length", str(b - a + 1)), ("Content-Range", f"bytes {a}-{b}/{n}")):
            if m or k != "Content-Range": self.send_header(k, v)
        self.end_headers()
        with open(path, "rb") as f:
            f.seek(a); left = b - a + 1
            while left > 0:
                c = f.read(min(1 << 18, left))
                if not c: break
                self.wfile.write(c); left -= len(c)
    def do_GET(self):
        u = urlparse(self.path); q = parse_qs(u.query)
        try:
            if u.path == "/":
                if self.headers.get("Host") not in (f"127.0.0.1:{PORT}", f"localhost:{PORT}"): return self.out(403, b"")
                page = open(os.path.join(HERE, "library.html"), encoding="utf-8").read().replace("__KEY__", KEY).replace("__VERSION__", VERSION).replace("__TITLE__", CFG.get("title", "Photo library"))
                return self.out(200, page.encode(), "text/html; charset=utf-8", extra=[("Referrer-Policy", "no-referrer"), ("X-Frame-Options", "DENY")])
            if not self.ok(q): return self.out(403, {"error": "Open the page again"})
            if u.path == "/api/home":
                load(); L = D["L"]; C = collections.Counter; day = time.strftime("%m-%d")
                return self.out(200, dict(near=sum(g["id"] not in picks and sum(marks.get(x["p"]) != "remove" for x in g["x"]) > 1 for g in D["N"]), lists=[[n, sum(marks.get(x["p"]) != "remove" for x in v)] for n, v in D["lists"].items()], total=len(L), albums=len({(x["w"], x["y"], x["a"]) for x in L}), videos=sum(x["v"] for x in L), gb=round(sum(x["b"] for x in L) / 2**30), people=C(x["w"] for x in L).most_common(), years=sorted(C(x["y"] for x in L).items(), reverse=True), marks=C(marks.get(x["p"], "") for x in L), day=day, today=[slim(x) for x in L if x["d"][5:10] == day and x["s"] != "last modified" and "screenshot" not in x["q"]][:200], drive=os.path.isdir(ROOT)))
            if u.path == "/api/timeline":
                R = pick(q); M = collections.OrderedDict()
                band = lambda x: f"{x['r']:g} star" + ("" if x["r"] == 1 else "s") if q.get("o", [""])[0] else x["d"][:4 if q.get("l", [""])[0] else 7]
                for x in R: M[band(x)] = M.get(band(x), 0) + 1
                return self.out(200, dict(total=len(R), months=list(M.items())))
            if u.path == "/api/items":
                R = pick(q); o = max(0, int(q["at"][0])); return self.out(200, [slim(x) for x in R[o:o + min(400, int(q["n"][0]))]])
            if u.path == "/api/slides": return self.out(200, slides(q))
            if u.path == "/api/music": return self.out(200, list(collections.Counter(v["b"] for v in songs().values()).items()))
            if u.path == "/api/songs":
                b = q.get("b", [""])[0]; S = [[k, v["n"]] for k, v in songs().items() if not b or v["b"] == b]
                random.shuffle(S); return self.out(200, S)
            if u.path.startswith("/song/"):
                v = songs().get(u.path[6:]); return self.film(v["p"]) if v else self.out(404, b"")
            if u.path == "/api/albums":
                G = collections.OrderedDict()
                for x in pick(q):
                    g = G.setdefault((x["w"], x["y"], x["a"]), dict(w=x["w"], y=x["y"], a=x["a"], n=0, v=0, c=None)); g["n"] += 1; g["v"] += x["v"]
                    if not x["v"] and (g["c"] is None or marks.get(x["p"]) == "fav"): g["c"] = x["id"]
                    g.setdefault("any", x["id"])
                return self.out(200, sorted(G.values(), key=lambda g: (g["y"], g["n"]), reverse=True))
            if u.path == "/api/moments":
                load(); near = q.get("set", [""])[0] == "near"; w, y = q.get("w", [""])[0], q.get("y", [""])[0]
                live = lambda g: [x for x in g["x"] if marks.get(x["p"]) != "remove"]
                A = [g for g in D["N" if near else "G"] if (not w or g["x"][0]["w"] == w) and (not y or g["x"][0]["y"] == y)]; T = [g for g in A if g["id"] not in picks and len(live(g)) > 1]
                return self.out(200, dict(left=len(T), spare=sum(len(live(g)) - 1 for g in T), agreed=sum(picks[g["id"]]["agreed"] for g in A if g["id"] in picks), choices=sum(g["id"] in picks for g in A), groups=[dict(id=g["id"], close=g["gap"] < .1, a=g["x"][0]["a"], x=[slim(x) for x in live(g)]) for g in T[:48 if near else 20]]))
            if u.path == "/api/summary": return self.out(200, read(os.path.join(HERE, "cleanup-summary.json"), {}))
            if u.path == "/api/jobs":
                J = []
                for j in CFG.get("jobs", []):
                    n, t = lines(j["done"]), lines(j["total"]) if j.get("total") else 0; f = X(j["done"]); age = time.time() - os.path.getmtime(f) if os.path.exists(f) else None
                    J.append(dict(name=j["name"], about=j["about"], link=j.get("link", ""), link_text=j.get("link_text", "Open"), n=n, t=t, state="waiting" if age is None or not n else "done" if t and n >= t else "running" if age < 300 else "stopped"))
                return self.out(200, J)
            m = re.match(r"/(t|big|film)/([0-9a-f]{20})$", u.path); load(); x = m and D["id"].get(m[2])
            if not x: return self.out(404, b"")
            src = os.path.join(ROOT, x["p"])
            if m[1] == "t": return self.out(200, open(small(x), "rb").read(), "image/jpeg", True)
            if m[1] == "film": return self.film(src)
            with BIG:
                im = Image.open(src); im.draft("RGB", (2000, 2000)); im = ImageOps.exif_transpose(im); im.thumbnail((2000, 2000)); b = io.BytesIO(); im.convert("RGB").save(b, "JPEG", quality=88)
            self.out(200, b.getvalue(), "image/jpeg", True)
        except (BrokenPipeError, ConnectionResetError): pass
        except Exception as e:
            try: self.out(404 if isinstance(e, (OSError, subprocess.TimeoutExpired)) else 400, {"error": type(e).__name__})
            except OSError: pass
    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0); body = self.rfile.read(min(n, 1 << 20))
        if not self.ok({}): return self.out(403, {})
        try:
            d = json.loads(body); load(); X_ = [D["id"][i] for i in d.get("ids", [])]
            if self.path == "/api/mark":
                if d["mark"] not in ("", "fav", "remove"): raise ValueError
                with LOCK:
                    for x in X_:
                        if d["mark"]: marks[x["p"]] = d["mark"]
                        else: marks.pop(x["p"], None)
                    with open(MARKS + ".part", "w") as f: json.dump(marks, f, indent=0)
                    os.replace(MARKS + ".part", MARKS)
                return self.out(200, collections.Counter(marks.values()))
            if self.path == "/api/moment":  # the photos to drop get a mark; what was suggested and chosen is kept, to improve the suggestions
                G = {g["id"]: g for g in D["G"] + D["N"]}
                with LOCK:
                    for c in d["choices"]:
                        g = G[c["id"]]; ps = {x["id"]: x["p"] for x in g["x"]}; drop = [ps[i] for i in c["drop"]]; shown = [ps[i] for i in c["shown"]]; told = [ps[i] for i in c["told"]]
                        picks[c["id"]] = dict(kept=[p for p in shown if p not in drop], dropped=drop, suggested_drop=told, agreed=set(told) == set(drop), when=time.strftime("%Y-%m-%d %H:%M:%S"))
                        for p in drop: marks[p] = "remove"
                    for f, v in ((PICKS, picks), (MARKS, marks)):
                        with open(f + ".part", "w") as h: json.dump(v, h, indent=0)
                        os.replace(f + ".part", f)
                return self.out(200, collections.Counter(marks.values()))
            if self.path == "/api/info":
                x = X_[0]; return self.out(200, dict(path=text(x["p"]), person=x["w"], year=x["y"], album=x["a"], size=x["b"], rating=x["r"], date=x["d"], source=x["s"], synced=x["sy"]))
            if self.path == "/api/show": subprocess.run(["open", "-R", os.path.join(ROOT, X_[0]["p"])]); return self.out(200, {})
            self.out(404, {})
        except (KeyError, ValueError, IndexError, TypeError): self.out(400, {"error": "bad request"})

if __name__ == "__main__":
    load(); url = f"http://127.0.0.1:{PORT}/"
    try: S = ThreadingHTTPServer(("127.0.0.1", PORT), H)
    except OSError: sys.exit(f"Already running? Try {url}")
    S.daemon_threads = True; S.handle_error = lambda *a: None if isinstance(sys.exc_info()[1], OSError) else ThreadingHTTPServer.handle_error(S, *a)  # pages closing early is normal
    print(f"{len(D['L']):,} photos and videos. Ready: {url}\nLeave this running. Press Ctrl+C to stop.", flush=True)
    if "--no-open" not in sys.argv: subprocess.run(["open", "-a", CFG.get("browser", "Google Chrome"), url])
    try: S.serve_forever()
    except KeyboardInterrupt: print("\nStopped.")

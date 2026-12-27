#!/usr/bin/env python3
"""KeepAlbumInRemote. Find blurry photos, with a blur level you choose by looking at examples from your own photos.

  Setup (once):  python3 -m venv venv && venv/bin/pip install pillow pillow-heif numpy
  Run:           venv/bin/python blur_review.py /path/to/photos
  Skip the examples if you know your level:  ... --score 80

1. Every photo is scored (0 = no detail, higher = sharper). Finished scores are kept, so you can stop and resume.
2. A page in your browser shows example photos at each level. You pick the level.
3. Photos below it are listed. You tick the ones you don't want.
It never moves or deletes anything: your ticks are saved to choices.json. Nothing leaves your computer.

The score measures fine detail. Patterned clothes and night-time grain can hide blur, and a plain
background or a soft old print can look blurry, so always look before removing anything."""
import argparse, bisect, hashlib, io, json, os, secrets, subprocess, sys, threading, time, warnings
from collections import deque
from concurrent.futures import ProcessPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse
try:
    import numpy as np, pillow_heif
    from PIL import Image, ImageOps
except ImportError: sys.exit("Missing tools. Run:  pip install pillow pillow-heif numpy")
warnings.filterwarnings("ignore"); pillow_heif.register_heif_opener(); Image.MAX_IMAGE_PIXELS = 300_000_000
TYPES = {".jpg", ".jpeg", ".heic", ".png", ".webp"}
LEVELS = [40, 60, 80, 120, 200, 400, 800, 1500, 3000]
tid = lambda p: hashlib.sha1(p.encode("utf-8", "surrogateescape")).hexdigest()[:20]

def shrink(data, size):
    im = Image.open(io.BytesIO(data))
    if im.format == "JPEG": im.draft("RGB", (size, size))
    im = ImageOps.exif_transpose(im).convert("RGB"); im.thumbnail((size, size), Image.BILINEAR); return im

def score(path, data, thumbs):
    o = {"p": path, "n": len(data)}
    try:
        im = shrink(data, 1024); a = np.asarray(im.convert("L"), dtype=np.float32)
        lap = -4*a[1:-1, 1:-1] + a[:-2, 1:-1] + a[2:, 1:-1] + a[1:-1, :-2] + a[1:-1, 2:]
        t = sorted(float(x.var()) for r in np.array_split(lap, 6, 0) for x in np.array_split(r, 6, 1) if x.size)
        o["sharp"] = round(t[-3] if len(t) > 3 else t[-1], 2)      # third-sharpest area, so a soft background is fine
        im.thumbnail((260, 260)); d = os.path.join(thumbs, tid(path)[:2]); os.makedirs(d, exist_ok=True)
        im.save(os.path.join(d, tid(path) + ".jpg"), quality=72)
    except Exception as e: o["err"] = f"{type(e).__name__}: {e}"[:120]
    return o

def scan(root, data):
    f = os.path.join(data, "scores.jsonl"); thumbs = os.path.join(data, "thumbs"); done = {}
    if os.path.exists(f):
        for l in open(f, encoding="utf-8"):
            try: x = json.loads(l); done[x["p"]] = x
            except ValueError: pass
    print("Looking for photos..."); found = {}
    for d, ds, fs in os.walk(root):
        ds[:] = sorted(x for x in ds if not x.startswith("."))
        for n in sorted(fs):
            if not n.startswith(".") and os.path.splitext(n)[1].lower() in TYPES:
                p = os.path.join(d, n); found[os.path.relpath(p, root)] = os.path.getsize(p)
    todo = [p for p, n in found.items() if p not in done or done[p]["n"] != n]
    print(f"{len(found):,} photos, {len(todo):,} still to score."); t0 = time.time(); q = deque(); n = 0
    if todo:
        with ProcessPoolExecutor(max(1, min(5, (os.cpu_count() or 2) - 1))) as ex, open(f, "a", encoding="utf-8") as out:
            def drain(keep):
                nonlocal n
                while len(q) > keep:
                    r = q.popleft().result(); done[r["p"]] = r; out.write(json.dumps(r) + "\n"); n += 1
                    if n % 200 == 0: out.flush(); print(f"\r{n:,} of {len(todo):,}, about {(len(todo)-n)*(time.time()-t0)/n/60:.0f} min left   ", end="", flush=True)
            for p in todo:                                          # one reader: much faster on external hard disks
                try:
                    with open(os.path.join(root, p), "rb") as h: b = h.read()
                except OSError as e: print(f"\nCould not read {p}: {e}"); continue
                q.append(ex.submit(score, p, b, thumbs)); drain(12)
            drain(0)
        print()
    bad = [p for p in found if "err" in done.get(p, {})]
    if bad: print(f"{len(bad)} photos could not be opened and are left out.")
    return sorted((done[p] for p in found if p in done and "sharp" in done[p]), key=lambda x: (x["sharp"], x["p"]))

PAGE = r"""<!doctype html><html lang=en><meta charset=utf-8><title>Blurry photo review</title><style>
:root{color-scheme:light dark;--b:#2563eb}body{font:15px -apple-system,"Segoe UI",sans-serif;margin:0 0 50px}header{position:sticky;top:0;z-index:2;background:Canvas;border-bottom:1px solid #8884;padding:12px 20px;display:flex;gap:12px;align-items:center;flex-wrap:wrap}
button,input[type=number]{font:inherit;padding:7px 16px;border-radius:99px;border:1px solid #8888;background:Canvas;color:CanvasText}button{cursor:pointer}button.b{background:var(--b);border-color:var(--b);color:#fff}input[type=number]{width:110px}
h1{font-size:22px;margin:20px 20px 4px}h2{font-size:17px;margin:26px 20px 8px;display:flex;gap:12px;align-items:center;flex-wrap:wrap}p{margin:4px 20px;max-width:75ch;opacity:.85}.g{display:grid;grid-template-columns:repeat(auto-fill,minmax(190px,1fr));gap:10px;padding:0 20px}
.c{border:3px solid #8884;border-radius:12px;overflow:hidden}.c.r{border-color:var(--b)}.c.r img{opacity:.4}img{width:100%;height:190px;object-fit:contain;background:#1118;display:block;cursor:zoom-in}label,small{display:block;padding:7px 9px;font-size:12px;overflow-wrap:anywhere}label{cursor:pointer}label input{transform:scale(1.3);margin-right:7px}
footer{padding:18px 20px;display:flex;gap:12px;align-items:center}dialog{border:0;padding:0;background:#111}dialog img{width:auto;height:auto;max-width:94vw;max-height:94vh;cursor:zoom-out}dialog::backdrop{background:#000b}[hidden]{display:none!important}</style>
<header id=h1><b>Choose your blur level</b><input id=v type=number min=1 step=1 aria-label="Blur level"><button class=b id=use>List photos below this</button><span id=cnt role=status></span></header>
<header id=h2 hidden><button id=back>Change level</button><b id=sum></b><button id=pt>Tick this page</button><button id=pu>Untick this page</button><button id=at>Tick all listed</button><button id=au>Untick all listed</button><span>Ticked = you don't want it. Click a photo to enlarge it. Ticks are saved as you go.</span></header><main id=m></main><footer id=f hidden><button id=prev>Previous</button><span id=pg></span><button id=next>Next</button></footer><dialog id=z><img alt=""></dialog><script>
const K="__KEY__",START=__START__,$=i=>document.getElementById(i),J=async(u,b)=>(await fetch(u,{headers:{"X-Key":K},...(b?{method:"POST",body:JSON.stringify(b)}:{})})).json();let T=0,P=0,O=0;
const el=(t,x,p)=>{const e=document.createElement(t);if(x)e.textContent=x;p.append(e);return e};
const pic=(x,p)=>{const c=el("div","",p);c.className="c";const i=el("img","",c);i.loading="lazy";i.alt="";i.src="/thumb?k="+K+"&i="+x.i;i.onclick=()=>{$("z").firstChild.src="/full?k="+K+"&i="+x.i;$("z").showModal()};return c};$("z").onclick=()=>$("z").close();
async function count(){const v=+$("v").value;if(v>0){const d=await J("/count?s="+v);$("cnt").textContent=d.n.toLocaleString()+" of "+d.all.toLocaleString()+" photos ("+d.pct+"%)"}}
async function levels(){$("h1").hidden=false;$("h2").hidden=$("f").hidden=true;const d=await J("/levels"),m=$("m");m.replaceChildren();el("h1","What counts as too blurry for you?",m);el("p","These are your own photos, from blurriest to sharpest. Find the first level where most photos look good to you, and choose that one. Only photos below it are listed, and you decide on each one.",m);el("p","The score measures fine detail. Patterned clothes, night-time grain and glare can hide a bad photo, and plain backgrounds or old prints can score low, so expect a few surprises.",m);
for(const l of d){const h=el("h2",l.max?"Sharpest: "+l.s.toLocaleString():"Level "+l.s.toLocaleString(),m);if(!l.max){el("span",l.n.toLocaleString()+" photos below ("+l.pct+"%)",h).style.fontWeight=400;const b=el("button","Choose "+l.s,h);b.onclick=()=>{$("v").value=l.s;open_(l.s)}}const g=el("div","",m);g.className="g";for(const x of l.x)el("small","Score "+x.s,pic(x,g))}if(!$("v").value)$("v").value=40;count();scrollTo(0,0)}
const open_=s=>{if(!(s>0))return;T=s;P=0;list()};
async function list(){const d=await J("/list?s="+T+"&p="+P),m=$("m");O=d.n;$("h1").hidden=true;$("h2").hidden=$("f").hidden=false;const sum=t=>$("sum").textContent="Below "+T+": "+d.n.toLocaleString()+" photos, "+t.toLocaleString()+" ticked in total";sum(d.t);m.replaceChildren();if(!d.x.length)el("p","No photos below this level.",m);const g=el("div","",m);g.className="g";g.style.marginTop="14px";
for(const x of d.x){const c=pic(x,g),l=el("label","",c),i=el("input","",l);i.type="checkbox";i.checked=x.t;c.classList.toggle("r",x.t);i.onchange=async()=>{const r=await J("/tick",{i:x.i,on:i.checked});c.classList.toggle("r",i.checked);sum(r.t)};l.append(x.s+" · "+x.p)}
$("pg").textContent="Page "+(P+1)+" of "+Math.max(1,Math.ceil(O/120));$("prev").disabled=!P;$("next").disabled=(P+1)*120>=O;scrollTo(0,0)}
$("prev").onclick=()=>{P--;list()};$("next").onclick=()=>{P++;list()};$("back").onclick=levels;const many=async(all,on)=>{await J("/tickmany",{s:T,p:all?-1:P,on});const y=scrollY;await list();scrollTo(0,y)};$("pt").onclick=()=>many(0,true);$("pu").onclick=()=>many(0,false);$("at").onclick=()=>many(1,true);$("au").onclick=()=>many(1,false);$("v").oninput=count;$("use").onclick=()=>open_(+$("v").value);$("v").onkeydown=e=>{if(e.key=="Enter")open_(+$("v").value)};if(START){$("v").value=START;open_(START)}else levels()</script></html>"""

def main():
    a = argparse.ArgumentParser(description="Find blurry photos, using a level you choose from examples."); a.add_argument("folder"); a.add_argument("--score", type=float, default=0, help="skip the examples and use this level")
    a.add_argument("--data", help="where scores and ticks are kept (default: ~/.blur-review)"); a.add_argument("--no-open", action="store_true"); a = a.parse_args()
    root = os.path.realpath(a.folder)
    if not os.path.isdir(root): sys.exit(f"Folder not found: {root}")
    data = a.data or os.path.join(os.path.expanduser("~/.blur-review"), tid(root)[:10]); os.makedirs(data, exist_ok=True)
    X = scan(root, data); S = [x["sharp"] for x in X]
    if not X: sys.exit("No photos found.")
    key = secrets.token_urlsafe(16); cf = os.path.join(data, "choices.json"); lock = threading.Lock(); ticks = set()
    if os.path.exists(cf): ticks = set(json.load(open(cf, encoding="utf-8"))["remove"])
    known = {x["p"] for x in X}; ticks &= known
    below = lambda s: bisect.bisect_left(S, s); pct = lambda n: round(100*n/len(X), 1)
    def examples(i, want=6):                                        # near position i, from different folders where possible
        near = sorted(range(max(0, i-150), min(len(X), i+150)), key=lambda j: abs(j-i)); out, seen = [], set()
        for again in (False, True):
            for j in near:
                d = os.path.dirname(X[j]["p"])
                if len(out) < want and j not in out and (again or d not in seen): out.append(j); seen.add(d)
        return [{"i": j, "s": X[j]["sharp"]} for j in sorted(out)]
    class H(BaseHTTPRequestHandler):
        def log_message(self, *_): pass
        def send(self, code, b, kind):
            self.send_response(code); self.send_header("Content-Type", kind); self.send_header("Content-Length", str(len(b))); self.send_header("Cache-Control", "private, max-age=3600" if kind == "image/jpeg" else "no-store"); self.end_headers(); self.wfile.write(b)
        def js(self, o): self.send(200, json.dumps(o).encode(), "application/json")
        def ok(self, q): return self.headers.get("Host") in (f"127.0.0.1:{port}", f"localhost:{port}") and key in (self.headers.get("X-Key"), q.get("k", [""])[0])
        def do_GET(self):
            u = urlparse(self.path); q = parse_qs(u.query)
            if u.path == "/" and self.headers.get("Host") in (f"127.0.0.1:{port}", f"localhost:{port}"): return self.send(200, PAGE.replace("__KEY__", key).replace("__START__", json.dumps(a.score)).encode(), "text/html; charset=utf-8")
            if not self.ok(q): return self.send(403, b"Not allowed", "text/plain")
            try:
                if u.path == "/count": n = below(float(q["s"][0])); return self.js({"n": n, "all": len(X), "pct": pct(n)})
                if u.path == "/levels": return self.js([{"s": l, "n": below(l), "pct": pct(below(l)), "x": examples(below(l))} for l in LEVELS if l < S[-1]] + [{"s": S[-1], "max": True, "x": examples(len(X)-1)}])
                if u.path == "/list":
                    n = below(float(q["s"][0])); p = max(0, int(q["p"][0]))*120
                    return self.js({"n": n, "t": len(ticks), "x": [{"i": j, "s": X[j]["sharp"], "p": X[j]["p"].encode("utf-8", "replace").decode(), "t": X[j]["p"] in ticks} for j in range(p, min(n, p+120))]})
                i = int(q["i"][0]); x = X[i] if i >= 0 else None
                if u.path == "/thumb": return self.send(200, open(os.path.join(data, "thumbs", tid(x["p"])[:2], tid(x["p"]) + ".jpg"), "rb").read(), "image/jpeg")
                if u.path == "/full":
                    o = io.BytesIO(); shrink(open(os.path.join(root, x["p"]), "rb").read(), 1600).save(o, "JPEG", quality=85); return self.send(200, o.getvalue(), "image/jpeg")
            except (KeyError, ValueError, IndexError, TypeError, OSError): pass
            self.send(404, b"Not found", "text/plain")
        def do_POST(self):
            if not self.ok({}) or self.path not in ("/tick", "/tickmany"): return self.send(403, b"Not allowed", "text/plain")
            try:
                d = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0)))); 
                if self.path == "/tick": i = int(d["i"]); assert i >= 0; names = [X[i]["p"]]
                else: n = below(float(d["s"])); k = int(d["p"]); names = [x["p"] for x in (X[:n] if k < 0 else X[k*120:min(n, k*120+120)])]
            except (KeyError, ValueError, IndexError, TypeError, AssertionError): return self.send(400, b"Bad request", "text/plain")
            with lock:
                ticks.update(names) if d.get("on") else ticks.difference_update(names)
                with open(cf + ".tmp", "w", encoding="utf-8") as f: json.dump({"folder": root, "remove": sorted(ticks)}, f, indent=1)
                os.replace(cf + ".tmp", cf)
            self.js({"t": len(ticks)})
    srv = ThreadingHTTPServer(("127.0.0.1", 0), H); port = srv.server_address[1]; url = f"http://127.0.0.1:{port}/"
    print(f"\nChoose your blur level here: {url}\nYour ticks are saved in {cf}\nPress Ctrl+C to stop.", flush=True)
    if not a.no_open:
        if sys.platform != "darwin" or subprocess.run(["open", "-a", "Google Chrome", url], stderr=subprocess.DEVNULL).returncode: __import__("webbrowser").open(url)
    try: srv.serve_forever()
    except KeyboardInterrupt: print("\nStopped.")
if __name__ == "__main__": main()

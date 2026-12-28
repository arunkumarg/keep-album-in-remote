#!/usr/bin/env python3
"""KeepAlbumInRemote: check the album plan in Chrome, with pictures, instead of in a spreadsheet.

  venv/bin/python review_albums.py            opens organize-plan.csv as a page: rename albums, or combine several into one
  venv/bin/python review_albums.py --apply    puts the names you saved (~/Downloads/album-changes.json) into organize-plan.csv

Run organize.py first to make the plan. This never moves a photo: organize.py --go does that."""
import base64, collections as C, concurrent.futures as F, csv, glob, hashlib, json, os, re, subprocess, sys, time
import organize as O
PAGE = O.H + "/organize-plan.html"; plain = lambda n: n in ("WhatsApp", "Screenshots", "Undated") or n.endswith("Everyday")
def plan():
    if not os.path.exists(O.PLAN): sys.exit("Make the plan first: organize.py")
    return list(csv.DictReader(open(O.PLAN, **O.E)))
def key(r):
    y = re.match(r"(?:month|days) (\d{4})", r["group"]); return r["person"], y[1] if y else r["year"], r["album"]
def small(p):
    """A small picture for the page, kept so the next page is quick"""
    d = O.X(O.cfg["cache"]) + "/plan"; os.makedirs(d, exist_ok=True); f = d + "/" + hashlib.sha1(p.encode("utf-8", "surrogateescape")).hexdigest() + ".jpg"
    if not os.path.exists(f):
        from PIL import Image, ImageOps
        try: import pillow_heif; pillow_heif.register_heif_opener()
        except ImportError: pass
        try:
            with Image.open(O.B + p) as i: i.draft("RGB", (400, 400)); ImageOps.fit(ImageOps.exif_transpose(i).convert("RGB"), (180, 168)).save(f, quality=60)
        except Exception: return ""
    return "data:image/jpeg;base64," + base64.b64encode(open(f, "rb").read()).decode()
def page():
    rows = plan(); K, _, _ = O.group(O.rows()); G = C.defaultdict(list); A = C.defaultdict(list); note = {}
    for p, k in K.items(): G[k].append(p)
    for r in rows:
        if r["album"]: A[key(r)] += G[(r["person"], r["year"], r["from_folder"], r["group"])]; note[key(r)] = note.get(key(r)) or r["note"]
    who = C.defaultdict(set); pick = {}
    for w, y, n in A: who[(y, n.lower())].add(w)
    for k, v in A.items():
        q = sorted(p for p in v if re.search(r"\.(jpe?g|png|heic|webp)$", p, re.I)); m = min(3, len(q)); pick[k] = [q[(2 * j + 1) * len(q) // (2 * m)] for j in range(m)]
    todo = sorted({p for v in pick.values() for p in v}); print(f"Making {len(todo):,} small pictures for {len(A):,} albums...", flush=True)
    with F.ThreadPoolExecutor(4) as x: img = dict(zip(todo, x.map(small, todo)))
    D = []
    for (w, y, n), v in sorted(A.items()):
        also = [] if plain(n) else sorted(who[(y, n.lower())] - {w})
        D.append(dict(w=w, y=y, n=n, c=len(v), s=", ".join(filter(None, [note[(w, y, n)], "also in " + " and ".join(also) if also else ""])), i=[img[p] for p in pick[(w, y, n)] if img[p]]))
    open(PAGE, "w", encoding="utf-8", errors="replace").write(HTML.replace("__ID__", hashlib.sha1(open(O.PLAN, "rb").read()).hexdigest()[:10]).replace("__D__", json.dumps(D).replace("</", "<\\/")))
    print(f"{len(D):,} albums, {sum(d['c'] for d in D):,} files. Page: {PAGE}")
    if "--no-open" not in sys.argv: subprocess.run(["open", "-a", O.cfg.get("browser", "Google Chrome"), PAGE])
def apply():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]; f = a or sorted(glob.glob(os.path.expanduser("~/Downloads/album-changes*.json")), key=os.path.getmtime)
    if not f: sys.exit("No saved names found. Click 'Save my changes' on the page first.")
    N = json.load(open(f[-1])); rows = plan(); hit = set()
    for r in rows:
        k = "/".join(key(r))
        if r["album"] and k in N: r["album"] = N[k]["n"]; hit.add(k)
    lost = set(N) - hit
    if lost: sys.exit(f"{len(lost)} of your names don't match this plan, such as {sorted(lost)[0]}. Nothing changed. Is {f[-1]} from an older plan?")
    os.replace(O.PLAN, O.PLAN + time.strftime(".%Y%m%d-%H%M%S"))
    with open(O.PLAN, "w", **O.E) as h: w = csv.DictWriter(h, O.HEAD); w.writeheader(); w.writerows(rows)
    print(f"Used {len(hit)} names from {f[-1]}. Next: organize.py --check, then organize.py --go")
HTML = r"""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width"><title>Album review</title><link rel=icon href="data:,"><style>
*{box-sizing:border-box}[hidden]{display:none!important}body{font:14px system-ui;margin:0;background:#f4f3f1;color:#222}header{position:sticky;top:0;z-index:5;background:#fff;border-bottom:1px solid #ddd;padding:10px 18px;display:flex;flex-wrap:wrap;gap:7px;align-items:center}
button,select,input{font:600 13px system-ui;border-radius:18px;border:1px solid #d8d6d2;background:#fff;padding:7px 13px;color:#222}button{cursor:pointer}button.on,button.go{background:#ffc72c;border-color:#ffc72c}button:focus-visible,input:focus-visible{outline:3px solid #1a66d8;outline-offset:1px}#q{width:210px;font-weight:400}#st{margin-left:auto;color:#666}
#wrap{display:flex}nav{position:sticky;top:55px;align-self:flex-start;height:calc(100vh - 55px);overflow:auto;width:108px;flex:none;padding:12px 8px}nav button{display:flex;justify-content:space-between;width:100%;border:0;background:none;padding:5px 10px}nav small{color:#777;font-weight:400}
main{flex:1;padding:4px 18px 110px;min-width:0}h2{font-size:17px;margin:20px 0 8px;scroll-margin-top:70px}.g{display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:11px}.c{background:#fff;border-radius:12px;overflow:hidden;border:2px solid transparent;content-visibility:auto;contain-intrinsic-size:270px 165px}.c.sel{border-color:#1a66d8}.c.chk{border-color:#ffc72c}.c.sel.chk{border-color:#1a66d8}.p{display:grid;grid-template-columns:repeat(3,1fr);gap:2px;height:84px;width:100%;padding:0;border:0;border-radius:0;background:#e6e4e0;position:relative;overflow:hidden}.p img{width:100%;height:84px;object-fit:cover}.p i{position:absolute;right:6px;top:6px;width:22px;height:22px;border-radius:50%;background:#fffd;border:1px solid #999;font:700 14px/20px system-ui;text-align:center}.sel .p i{background:#1a66d8;color:#fff}
.b{padding:7px 9px 9px}.b input{width:100%;border-radius:7px;padding:5px 7px}.b input.ed{background:#fff6d6}.b div{color:#666;font-size:12px;margin:4px 2px 0}.sg{background:#fff6d6;border-radius:12px;padding:9px 13px;margin:8px 0;display:flex;gap:10px;align-items:center;justify-content:space-between}
#bar{position:fixed;left:50%;bottom:18px;transform:translateX(-50%);background:#222;color:#fff;border-radius:26px;padding:10px 14px;display:flex;gap:8px;align-items:center;z-index:9;box-shadow:0 6px 24px #0005}#bar input{width:310px}</style>
<header><button data-f=events class=on>Events</button><button data-f=check>Names to check</button><button data-f=shared>Shared</button><button data-f=joins>Suggested to combine</button><button data-f=plain>Everyday &amp; WhatsApp</button><button data-f=ed>My changes</button><select id=w aria-label=Person><option value="">Everyone</select><input id=q type=search placeholder="Search albums" aria-label="Search albums"><span id=st role=status></span><button class=go id=save>Save my changes</button></header>
<div id=wrap><nav id=nav aria-label=Years></nav><main id=main></main></div>
<div id=bar hidden><b id=bn></b><input id=bi aria-label="Name for the combined album"><button class=go id=bc>Combine</button><button id=bx>Cancel</button></div>
<script>const D=__D__;
const KEY="album-review-__ID__",$=s=>document.querySelector(s),plain=n=>/^(WhatsApp|Screenshots|Undated)$|Everyday$/.test(n);
let E={};try{E=JSON.parse(localStorage.getItem(KEY)||"{}")}catch(e){}
let f="events",sel=new Set;const id=d=>d.w+"/"+d.y+"/"+d.n,nm=d=>E[id(d)]?.n??d.n,own=d=>E[id(d)]?.w??d.w;
function keep(){try{localStorage.setItem(KEY,JSON.stringify(E))}catch(e){}stat()}
function set(d,n,w){n=n.trim().replace(/[\/:]/g,"-")||d.n;w=w||own(d);if(n==d.n&&w==d.w)delete E[id(d)];else E[id(d)]={n,w}}
function stat(){const k=Object.keys(E).length;$("#st").textContent=k?k+(k==1?" change":" changes")+" kept on this page":"No changes yet"}
function joins(){const m=new Map;for(const d of D){if(plain(d.n))continue;const k=own(d)+"|"+d.y+"|"+nm(d).split(" - ")[0];m.set(k,[...(m.get(k)||[]),d])}return[...m.values()].filter(v=>v.length>1&&new Set(v.map(nm)).size>1)}
const T={events:d=>!plain(d.n),plain:d=>plain(d.n),check:d=>/busy day/.test(d.s),shared:d=>/also in/.test(d.s),ed:d=>E[id(d)],joins:()=>false};
function card(d){const c=document.createElement("div");c.className="c"+(sel.has(d)?" sel":"")+(/busy day/.test(d.s)?" chk":"");const p=document.createElement("button");p.className="p";p.setAttribute("aria-label","Select "+nm(d));p.setAttribute("aria-pressed",sel.has(d));for(const s of d.i.slice(0,3)){const i=new Image;i.loading="lazy";i.alt="";i.src=s;p.append(i)}const t=document.createElement("i");t.textContent=sel.has(d)?"\u2713":"";p.append(t);
p.onclick=()=>{sel.has(d)?sel.delete(d):sel.add(d);const o=sel.has(d);c.classList.toggle("sel",o);t.textContent=o?"\u2713":"";p.setAttribute("aria-pressed",o);bar()};
const b=document.createElement("div");b.className="b";const n=document.createElement("input");n.value=nm(d);n.title=nm(d);n.setAttribute("aria-label","Album name");n.classList.toggle("ed",!!E[id(d)]);n.onchange=()=>{set(d,n.value);n.value=nm(d);n.classList.toggle("ed",!!E[id(d)]);keep()};n.onkeydown=e=>{if(e.key=="Enter"){n.blur()}};const l=document.createElement("div");l.textContent=[own(d)+(own(d)!=d.w?" (from "+d.w+")":""),d.c.toLocaleString()+(d.c==1?" file":" files"),d.s].filter(Boolean).join(" \u00b7 ");b.append(n,l);c.append(p,b);return c}
function grid(v){const g=document.createElement("div");g.className="g";g.append(...v.map(card));return g}
function show(top){const q=$("#q").value.trim().toLowerCase(),w=$("#w").value,M=$("#main"),O=[],Y=new Map;document.querySelectorAll("[data-f]").forEach(b=>{b.classList.toggle("on",b.dataset.f==f&&!q);b.setAttribute("aria-pressed",b.dataset.f==f&&!q)});
if(f=="joins"&&!q){for(const v of joins()){if(w&&own(v[0])!=w)continue;const base=nm(v[0]).split(" - ")[0],h=document.createElement("div"),s=document.createElement("span"),b=document.createElement("button");h.className="sg";s.textContent=`${own(v[0])} ${v[0].y}: ${v.length} albums, ${v.reduce((t,d)=>t+d.c,0).toLocaleString()} files`;b.className="go";b.textContent="Combine into \u201c"+base+"\u201d";b.onclick=()=>{v.forEach(d=>set(d,base));keep();const y=scrollY;show();scrollTo(0,y)};h.append(s,b);O.push(h,grid(v))}}
else{const L=D.filter(d=>(q?(nm(d)+" "+d.n+" "+d.y+" "+d.w).toLowerCase().includes(q):T[f](d))&&(!w||own(d)==w||d.w==w));for(const d of L)Y.set(d.y,[...(Y.get(d.y)||[]),d]);for(const y of[...Y.keys()].sort()){const v=Y.get(y).sort((a,b)=>nm(a)<nm(b)?-1:nm(a)>nm(b)?1:0),h=document.createElement("h2");h.id="y"+y;h.textContent=`${y} \u00b7 ${v.length} album${v.length==1?"":"s"}`;O.push(h,grid(v))}}
if(!O.length){const e=document.createElement("p");e.textContent=f=="ed"?"You haven't changed anything yet.":"Nothing here.";O.push(e)}M.replaceChildren(...O);
$("#nav").replaceChildren(...[...Y.keys()].sort().map(y=>{const b=document.createElement("button");b.append(y);const s=document.createElement("small");s.textContent=Y.get(y).length;b.append(s);b.onclick=()=>document.getElementById("y"+y).scrollIntoView();return b}));if(top)scrollTo(0,0);stat()}
function bar(){const v=[...sel];$("#bar").hidden=v.length<1;if(!v.length)return;$("#bn").textContent=v.length+" selected";$("#bi").value=nm(v[0]).split(" - ")[0];$("#bc").textContent=v.length>1?"Combine":"Change";const ys=new Set(v.map(d=>own(d)+d.y));$("#bc").disabled=ys.size>1;if(ys.size>1)$("#bn").textContent="Choose one person and year"}
$("#bc").onclick=()=>{const n=$("#bi").value,y=scrollY;sel.forEach(d=>set(d,n));sel.clear();keep();bar();show();scrollTo(0,y)};$("#bx").onclick=()=>{sel.clear();bar();const y=scrollY;show();scrollTo(0,y)};
document.querySelectorAll("[data-f]").forEach(b=>b.onclick=()=>{f=b.dataset.f;$("#q").value="";show(1)});$("#w").onchange=()=>show(1);$("#q").oninput=()=>show(1);
$("#save").onclick=()=>{const a=document.createElement("a");a.href=URL.createObjectURL(new Blob([JSON.stringify(E,null,1)]));a.download="album-changes.json";a.click();$("#st").textContent="Saved. Next, run: review_albums.py --apply"};
for(const x of[...new Set(D.map(d=>d.w))].sort())$("#w").append(new Option(x,x));const h=location.hash.slice(1);if(T[h])f=h;const B=(k,n)=>{const b=document.querySelector(`[data-f=${k}]`);b.textContent+=` (${n})`};B("events",D.filter(T.events).length);B("check",D.filter(T.check).length);B("shared",D.filter(T.shared).length);B("joins",joins().length);show()</script>"""
if __name__ == "__main__": apply() if "--apply" in sys.argv else page()

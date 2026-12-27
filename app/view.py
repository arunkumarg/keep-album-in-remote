#!/usr/bin/env python3
"""KeepAlbumInRemote. View and search the photo index in Chrome.   Run:  python3 view.py      Stop: Ctrl+C
Works only on this Mac. Never changes photos; it only saves your corrections to albums.csv."""
import csv, json, os, secrets, shutil, subprocess, sys, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, "library.config.json"))); DRIVE = os.path.expanduser(CFG["root"]).rstrip("/") + "/"
EDIT = ["your_person", "your_year", "notes"]
KEY = secrets.token_urlsafe(16)
LOCK = threading.Lock()

def load(name):
    with open(os.path.join(HERE, name), newline="", encoding="utf-8-sig", errors="surrogateescape") as f:
        r = csv.DictReader(f)
        return r.fieldnames, list(r)

print("Loading the index...")
AF, albums = load("albums.csv")
FF, files = load("master-index.csv")
PEOPLE = sorted({r["person"] for r in files} - set(CFG.get("hide", [])))
for i, r in enumerate(albums): r["_id"] = i
for i, r in enumerate(files): r["_id"] = i
for rows in (albums, files):
    for r in rows: r["_s"] = " ".join(str(v) for k, v in r.items() if k != "_id").lower()

def save_albums():
    path = os.path.join(HERE, "albums.csv")
    if not os.path.exists(path + ".original"): shutil.copy2(path, path + ".original")
    with open(path + ".tmp", "w", newline="", encoding="utf-8-sig", errors="surrogateescape") as f:
        w = csv.DictWriter(f, AF, extrasaction="ignore"); w.writeheader(); w.writerows(albums)
    os.replace(path + ".tmp", path)

def query(q):
    g = lambda k: q.get(k, [""])[0]
    rows = albums if g("tab") == "albums" else files
    words = g("q").lower().split()
    out = [r for r in rows if all(w in r["_s"] for w in words)
           and (not g("person") or r["person"] == g("person")) and (not g("year") or r["year"] == g("year"))
           and (not g("album") or r["album"] == g("album")) and (not g("type") or r.get("type") == g("type"))
           and (g("move") != "1" or (r["suggested_year"] != "same" if rows is albums else r["move"] == "yes"))]
    s = g("sort")
    if s in (AF if rows is albums else FF):
        num = s in ("files", "photos", "videos", "size_mb", "size_bytes")
        out.sort(key=(lambda r: float(r[s] or 0)) if num else (lambda r: r[s].lower()), reverse=g("desc") == "1")
    size = sum(float(r["size_mb"]) / 1024 if rows is albums else int(r["size_bytes"]) / 2**30 for r in out)
    p = max(0, int(g("page") or 0))
    return {"total": len(out), "gb": round(size, 1), "rows": [{k: v for k, v in r.items() if k != "_s"} for r in out[p*200:(p+1)*200]]}

PAGE = r"""<!doctype html><html lang=en><meta charset=utf-8><title>Photo index</title><style>
:root{color-scheme:light dark;--b:#2563eb;--l:#8884}*{box-sizing:border-box}body{font:14px -apple-system,sans-serif;margin:0}
header{position:sticky;top:0;background:Canvas;border-bottom:1px solid var(--l);padding:12px 18px;display:flex;gap:10px;flex-wrap:wrap;align-items:center;z-index:2}
input,select,button{font:inherit;padding:7px 12px;border:1px solid #8888;border-radius:99px;background:Canvas;color:CanvasText}#q{flex:1;min-width:220px}button{cursor:pointer}button.on{background:var(--b);border-color:var(--b);color:#fff}
#wrap{overflow-x:auto}table{border-collapse:collapse;width:100%}th,td{text-align:left;padding:8px 12px;border-bottom:1px solid var(--l);vertical-align:top;overflow-wrap:anywhere;min-width:70px}th{cursor:pointer;white-space:nowrap}
td.w{min-width:240px}td.n{text-align:right}td.m{color:#15803d;font-weight:600}td input,td select{padding:4px 8px;border-radius:8px;width:100%;min-width:84px}a{color:var(--b);cursor:pointer;text-decoration:underline}
footer{padding:14px 18px;display:flex;gap:12px;align-items:center}@media(prefers-color-scheme:dark){td.m{color:#4ade80}a{color:#93b4ff}}</style>
<header><button id=albums>Albums</button><button id=files>All files</button><input id=q type=search placeholder="Search names, folders, dates..." aria-label=Search>
<select id=person aria-label=Person></select><select id=year aria-label=Year></select><select id=type aria-label=Type><option value="">All types<option>photo<option>video<option>other</select>
<label><input type=checkbox id=move> Only suggested changes</label><button id=clear>Clear</button><b id=count></b><span id=msg role=status></span></header>
<div id=wrap><table><thead></thead><tbody></tbody></table></div><footer><button id=prev>Previous</button><span id=pg></span><button id=next>Next</button></footer><script>
const KEY="__KEY__",OPT=__OPT__,$=i=>document.getElementById(i);let tab="albums",page=0,sort="",desc=0,album="",tot=0,seq=0;
const C={albums:[["person","Person"],["year","Year"],["album","Album"],["files","Files"],["size_mb","MB"],["photo_years","Photo dates"],["suggested_year","Suggested"],["last_synced","Last synced"],["your_person","Your person"],["your_year","Your year"],["notes","Notes"]],
files:[["file_name","File"],["person","Person"],["year","Year"],["folder","Folder"],["type","Type"],["size_bytes","MB"],["best_date","Best date"],["best_date_from","Date from"],["last_modified","Modified"],["last_synced","Synced from phone"],["cleaned_on","Cleaned on"],["first_location","Original place"],["created","Created"],["last_opened","Last opened"],["new_path","Suggested new place"],["reason","Reason"]]};
const fill=(s,l,a)=>{s.replaceChildren(new Option(l,""),...a.map(x=>new Option(x,x)))};fill($("person"),"Everyone",OPT.p);fill($("year"),"All years",OPT.y);
const post=async(u,b)=>{const r=await fetch(u,{method:"POST",headers:{"X-Key":KEY,"Content-Type":"application/json"},body:JSON.stringify(b)});$("msg").textContent=await r.text();return r.ok};
async function go(){const my=++seq,p=new URLSearchParams({tab,q:$("q").value,person:$("person").value,year:$("year").value,type:tab=="files"?$("type").value:"",move:$("move").checked?1:"",album:tab=="files"?album:"",sort,desc,page});
const d=await(await fetch("/data?"+p,{headers:{"X-Key":KEY}})).json();if(my!=seq)return;tot=d.total;$("count").textContent=tot.toLocaleString()+(tab=="albums"?" albums, ":" files, ")+d.gb+" GB"+(album&&tab=="files"?" in "+album:"");
$("albums").className=tab=="albums"?"on":"";$("files").className=tab=="files"?"on":"";$("type").hidden=tab=="albums";$("pg").textContent="Page "+(page+1)+" of "+Math.max(1,Math.ceil(tot/200));$("prev").disabled=!page;$("next").disabled=(page+1)*200>=tot;
const h=document.createElement("tr");for(const[k,t]of C[tab]){const e=document.createElement("th");e.textContent=t+(sort==k?(desc?" ↓":" ↑"):"");e.onclick=()=>{desc=sort==k?1-desc:0;sort=k;page=0;go()};h.append(e)}document.querySelector("thead").replaceChildren(h);
document.querySelector("tbody").replaceChildren(...d.rows.map(r=>{const tr=document.createElement("tr");for(const[k]of C[tab]){const td=document.createElement("td");let v=r[k];
if(["your_person","your_year","notes"].includes(k)){const i=document.createElement(k=="your_person"?"select":"input");if(k=="your_person"){fill(i,"",__PEOPLE__)}if(k=="your_year")i.placeholder="2009 / keep";i.value=v;i.setAttribute("aria-label",k.replace("_"," ")+" for "+r.album);i.onchange=async()=>{if(await post("/edit",{id:r._id,field:k,value:i.value.trim()}))r[k]=i.value.trim();else i.value=r[k]};td.append(i)}
else if(k=="album"||k=="file_name"){const a=document.createElement("a");a.textContent=v;a.title=k=="album"?"Show its files":"Show in Finder";a.onclick=()=>{if(k=="album"){tab="files";album=v;$("person").value=r.person;$("year").value=r.year;$("q").value="";sort="";page=0;go()}else post("/reveal",{id:r._id})};td.className="w";td.append(a)}
else{if(k=="size_bytes")v=(v/1048576).toFixed(1);td.textContent=v;if(["files","size_mb","size_bytes"].includes(k))td.className="n";if(["folder","new_path","photo_years"].includes(k))td.className="w";if(k=="suggested_year"&&v!="same")td.className="m"}tr.append(td)}return tr}));scrollTo(0,0)}
let t;$("q").oninput=()=>{clearTimeout(t);t=setTimeout(()=>{page=0;go()},250)};for(const i of["person","year","type","move"])$(i).onchange=()=>{page=0;go()};
for(const i of["albums","files"])$(i).onclick=()=>{tab=i;album="";sort="";page=0;go()};$("clear").onclick=()=>{$("q").value=$("person").value=$("year").value=$("type").value=album="";$("move").checked=false;sort="";page=0;go()};
$("prev").onclick=()=>{page--;go()};$("next").onclick=()=>{page++;go()};go()</script></html>"""

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def send(self, code, body, kind="text/plain"):
        b = body.encode("utf-8", "replace")
        self.send_response(code); self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Content-Length", str(len(b))); self.send_header("Cache-Control", "no-store"); self.end_headers(); self.wfile.write(b)
    def local(self): return self.headers.get("Host", "") in (f"127.0.0.1:{PORT}", f"localhost:{PORT}")
    def do_GET(self):
        u = urlparse(self.path)
        if not self.local(): return self.send(403, "Not allowed")
        if u.path == "/":
            opt = {"p": sorted({r["person"] for r in files}), "y": sorted({r["year"] for r in files}, reverse=True)}
            return self.send(200, PAGE.replace("__KEY__", KEY).replace("__OPT__", json.dumps(opt)).replace("__PEOPLE__", json.dumps(PEOPLE).replace("<", "\\u003c")), "text/html")
        if u.path == "/data" and self.headers.get("X-Key") == KEY: return self.send(200, json.dumps(query(parse_qs(u.query))), "application/json")
        self.send(404, "Not found")
    def do_POST(self):
        if not self.local() or self.headers.get("X-Key") != KEY: return self.send(403, "Not allowed")
        try:
            d = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0)))); i = int(d["id"])
            if i < 0: raise ValueError
            if self.path == "/reveal":
                p = DRIVE + files[i]["current_path"]
                if not os.path.exists(p): return self.send(404, "Not found. Is the drive connected?")
                subprocess.run(["open", "-R", p]); return self.send(200, "Shown in Finder")
            if self.path == "/edit" and d["field"] in EDIT:
                v = str(d["value"])[:500]
                if d["field"] == "your_year" and v and v.lower() != "keep" and not (v.isdigit() and 1990 <= int(v) <= 2026): return self.send(400, "Use a year like 2009, or keep")
                if d["field"] == "your_person" and v not in ["", *PEOPLE]: return self.send(400, "Unknown person")
                with LOCK:
                    r = albums[i]; r[d["field"]] = v; r["_s"] = " ".join(str(x) for k, x in r.items() if k not in ("_id", "_s")).lower(); save_albums()
                return self.send(200, "Saved")
        except (ValueError, KeyError, IndexError, TypeError): pass
        self.send(400, "Could not do that")

if __name__ == "__main__":
    try: srv = ThreadingHTTPServer(("127.0.0.1", 8765), H)
    except OSError: srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
    PORT = srv.server_address[1]; url = f"http://127.0.0.1:{PORT}/"
    print(f"Ready: {url}\nLeave this running while you use the page. Press Ctrl+C to stop.")
    if "--no-open" not in sys.argv: subprocess.run(["open", "-a", "Google Chrome", url])
    try: srv.serve_forever()
    except KeyboardInterrupt: print("\nStopped.")

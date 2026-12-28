#!/usr/bin/env python3
"""KeepAlbumInRemote. Try the tool on sample pictures, without touching your own.

  venv/bin/python demo.py          makes the demo in ~/KeepAlbumDemo and opens it
  To remove it, delete the ~/KeepAlbumDemo folder.

Downloads about 80 free Unsplash photos through picsum.photos (about 10 MB), then adds near-identical, slightly
blurred and dark copies, so there is something to clean up. Names, albums, dates,
jobs and clean-up totals are made up."""
import concurrent.futures as F, datetime as D, io, json, os, random, shutil, subprocess, sys, time, urllib.request as U
from PIL import Image, ImageEnhance, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); T = os.path.expanduser("~/KeepAlbumDemo") if len(sys.argv) < 2 or sys.argv[1].startswith("-") else os.path.abspath(sys.argv[1]); A, B = T + "/app", T + "/drive/"
if os.path.exists(T): sys.exit(f"{T} already exists. Delete it first to start again, or open it with: {sys.executable} {A}/library.py")
Y = D.date.today().year; today = lambda y: f"{y}-{D.date.today():%m-%d}".replace("-02-29", "-02-28")
ALBUMS = [("Family", f"{Y-1}-11-14", "Coast weekend", [10, 12, 13, 14, 16, 37]), ("Asha", f"{Y-1}-10-18", "Autumn walks", [15, 17, 18, 28, 33, 89]), ("Ravi", f"{Y-1}-08-22", "Road trip", [46, 54, 59, 69, 85, 103, 110]),
    ("Family", today(Y-1), "Greek islands", [49, 74, 77, 124, 128]), ("Asha", f"{Y-2}-04-12", "Garden in spring", [25, 55, 82, 102, 106, 41]), ("Ravi", f"{Y-2}-01-19", "Mountains", [29, 66, 67, 79, 121]), ("Ravi", f"{Y-2}-03-03", "Desk", [20, 24, 26, 60]),
    ("Family", today(Y-2), "City break", [43, 57, 84, 122, 61, 78]), ("Asha", f"{Y-3}-07-13", "Farm visit", [75, 76, 90, 107, 112, 98]), ("Ravi", f"{Y-3}-03-23", "Old cars and barns", [111, 99, 34, 45]),
    ("Family", today(Y-3), "Lake and forest", [11, 62, 70, 71, 83, 93, 95]), ("Asha", f"{Y-4}-02-11", "Cafe mornings", [30, 42, 63]), ("Ravi", today(Y-4), "Lighthouse", [58, 68, 51, 50]), ("Family", today(Y-5), "Beach holiday", [92, 108, 109, 116, 65])]
def get(i):
    for n in range(3):
        try:
            with U.urlopen(U.Request(f"https://picsum.photos/id/{i}/1200/800", headers={"User-Agent": "photo-demo"}), timeout=30) as r: return i, Image.open(io.BytesIO(r.read())).convert("RGB")
        except Exception:
            if n == 2: return i, None
print("Downloading sample pictures")
with F.ThreadPoolExecutor(8) as x: P = dict(x.map(get, sorted({i for a in ALBUMS for i in a[3]})))
if sum(p is not None for p in P.values()) < 20: sys.exit("Couldn't download enough pictures. Check your internet and try again.")
random.seed(4); n = 1200; truth = []
for who, day, album, ids in ALBUMS:
    t = D.datetime.fromisoformat(day + " 09:10:00")
    for k, i in enumerate(ids):
        if P[i] is None: continue
        t += D.timedelta(minutes=random.randint(9, 50)); g = []
        for v in range(random.choice([1, 2, 2, 3]) if k % 2 == 0 else 1):
            im = P[i]; w, h = im.size
            if v: im = im.crop((8 * v, 5 * v, w - 6 * v, h - 7 * v)).resize((w, h))
            if v == 1: im = im.filter(ImageFilter.GaussianBlur(1.6))
            if v == 2: im = ImageEnhance.Brightness(im).enhance(.55)
            n += 1; p = f"Pictures/{who}/{day[:4]}/{album}/IMG_{n}.jpg"; s = t + D.timedelta(seconds=4 * v); os.makedirs(os.path.dirname(B + p), exist_ok=True)
            e = im.getexif(); e[306] = s.strftime("%Y:%m:%d %H:%M:%S"); im.save(B + p, quality=90, exif=e); os.utime(B + p, (s.timestamp(),) * 2); g.append(p)
        if len(g) > 1: truth.append(g)
os.makedirs(A); json.dump(truth, open(T + "/made-up-duplicates.json", "w"))
for f in ("library.py", "library.html", "VERSION", "make_index.py", "rate.py", "library.config.sample.json"): shutil.copy2(f"{H}/{f}", A)
shutil.copytree(H + "/vision", A + "/vision"); shutil.copytree(H + "/music-small", A + "/music-small")
# Sample jobs and totals, so Activity and Summary have something to show
def job(name, about, share):
    f = f"{T}/jobs/{name}"; os.makedirs(T + "/jobs", exist_ok=True); N = n - 1200; j = dict(name=name, about=about, done=f + ".done", total=f + ".all")
    for k, v in (("done", int(N * share)), ("total", N)): open(j[k], "w").write("sample\n" * v)
    if share < 1: os.utime(j["done"], (time.time() + 864000,) * 2)  # keeps the sample job showing as running
    return j
JOBS = [job("S3 backup", "Uploads Pictures to your private S3 bucket. Only reads the drive.", .63), job("Quality rating", "Rates every photo from its preview. Only reads.", 1), job("Foggy face check", "Finds faces lost in light. Only reads.", 1)]
JOBS[0].update(link="https://s3.console.aws.amazon.com/", link_text="Open in S3")
gone = lambda folder, name, photos, videos, gb: dict(folder=folder, name=name, photos=photos, videos=videos, other=0, bytes=int(gb * 2**30), here=photos + videos)
json.dump(dict(since=f"1 December {Y-1}", counted=f"{Y-1}-12-27 21:00", done=[["Phone files backed up and checked", str(n - 1200)], ["Files moved to the correct year", "14"], ["WhatsApp files given clear, dated names", "22"]],
    removed=[gone("Duplicates", "Exact duplicates", 38, 0, .29), gone("Dont-want", "Marked \"Don't want\" in the library", 9, 0, .07), gone("Blurry", "Blurry, dark or blank", 6, 0, .04), gone("Web-images", "Memes, screenshots and web images", 4, 0, .01), gone("Short-videos", "Very short videos", 0, 3, .02)]), open(A + "/cleanup-summary.json", "w"))
c = json.load(open(A + "/library.config.sample.json")); c.update(title="Demo library", root=T + "/drive", cache=T + "/cache", review=T + "/review", port=8767, jobs=JOBS); json.dump(c, open(A + "/library.config.json", "w"), indent=2)
for s in ("make_index.py", "rate.py"):
    if subprocess.run([sys.executable, f"{A}/{s}"]).returncode: print(f"{s} didn't finish. The library still opens, without what it adds.")
if "--no-open" not in sys.argv: os.execv(sys.executable, [sys.executable, A + "/library.py"])

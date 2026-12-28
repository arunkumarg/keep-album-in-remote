#!/usr/bin/env python3
"""Download the slideshow's background music into assets/music, with credits. Run once; files already there are kept.
You don't need this for music: smaller copies are in music-small, and are used for any song that isn't downloaded.

  python3 get_music.py            download the full-quality songs
  python3 get_music.py --check    only show the sizes

All tracks are by Kevin MacLeod (incompetech.com), under Creative Commons Attribution 4.0.
"""
import http.client, os, sys, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "assets", "music")
FROM = "https://incompetech.com/music/royalty-free/mp3-royaltyfree/"
ALBUMS = {
    "Warm acoustic": ["Morning", "Evening", "Almost Bliss", "Windswept", "Cattails", "Clear Air", "Enchanted Journey", "Canon in D for Two Harps"],
    "Happy days": ["Carefree", "Life of Riley", "Fretless", "Carpe Diem", "Simple Duet", "Dream Culture", "Glitter Blast", "Pepper's Theme"],
}

def ask(title, method="GET"):
    r = urllib.request.Request(FROM + urllib.parse.quote(title + ".mp3"), method=method, headers={"User-Agent": "Mozilla/5.0"})
    return urllib.request.urlopen(r, timeout=60)

def main():
    total = 0; credits = ["# Music credits", "", "All tracks by Kevin MacLeod (incompetech.com), licensed under Creative Commons: By Attribution 4.0", "https://creativecommons.org/licenses/by/4.0/", ""]
    for album, titles in ALBUMS.items():
        credits += [f"## {album}", ""]
        for t in titles:
            credits.append(f'- "{t}" Kevin MacLeod (incompetech.com)'); f = os.path.join(OUT, album, t + ".mp3")
            if "--check" in sys.argv:
                with ask(t, "HEAD") as r: n = int(r.headers["Content-Length"]); kind = r.headers["Content-Type"]
                total += n; print(f"{n / 1e6:6.1f} MB  {kind}  {album} / {t}", flush=True); continue
            if os.path.exists(f): continue
            with ask(t) as r: data = r.read()
            if not (data[:3] == b"ID3" or data[:1] == b"\xff"): sys.exit(f"{t}: that wasn't an MP3 file, so nothing was saved for it.")
            os.makedirs(os.path.dirname(f), exist_ok=True)
            with open(f + ".part", "wb") as h: h.write(data)
            os.replace(f + ".part", f); total += len(data); print(f"{len(data) / 1e6:6.1f} MB  {album} / {t}", flush=True)
        credits.append("")
    print(f"{total / 1e6:.0f} MB")
    if "--check" not in sys.argv:
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, "CREDITS.md"), "w") as h: h.write("\n".join(credits))

if __name__ == "__main__":
    try: main()
    except (OSError, http.client.HTTPException) as e: sys.exit(f"Couldn't download the songs ({e}). The slideshow still has music: it uses the smaller copies in music-small. Run this again later for full quality.")

#!/usr/bin/env python3
"""KeepAlbumInRemote: check that every photo on your drive is in your S3 bucket, with the right size. Changes nothing.

  python3 s3_check.py

Writes s3-old-copies.txt: files in S3 that aren't on the drive under that name, such as copies from before you organized
your albums. S3 can't rename files, so new album names mean uploading again. Delete old copies yourself, and only after
this check says everything is there. Needs the AWS tool and the "s3" part of library.config.json."""
import json, os, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); c = json.load(open(H + "/library.config.json")); s = c.get("s3", {}); root = os.path.expanduser(c["root"]).rstrip("/") + "/"
if not s.get("bucket"): sys.exit("Set the bucket in library.config.json first.")
if not os.path.isdir(root + "Pictures"): sys.exit("The drive isn't connected, or root in library.config.json is wrong.")
have = {}
for d, _, fs in os.walk(root + "Pictures"):
    for f in fs:
        if not f.startswith("._") and f != ".DS_Store": have[os.path.join(d, f)[len(root):]] = os.path.getsize(os.path.join(d, f))
print(f"{len(have):,} files on the drive. Reading the list from S3...", flush=True); up = {}; token = None
while True:   # 20,000 names at a time
    q = ["aws", "s3api", "list-objects-v2", "--bucket", s["bucket"], "--prefix", "Pictures/", "--region", s.get("region", "us-east-1"), "--profile", s.get("profile", "default"), "--output", "json", "--max-items", "20000", "--query", "{C: Contents[].[Key, Size], NextToken: NextToken}"] + (["--starting-token", token] if token else [])
    r = subprocess.run(q, capture_output=True, text=True)
    if r.returncode: sys.exit("Couldn't read the bucket: " + r.stderr.strip()[-300:])
    o = json.loads(r.stdout or "{}") or {}; up.update({k: n for k, n in o.get("C") or []}); token = o.get("NextToken")
    if not token: break
miss = sorted(set(have) - set(up)); size = sorted(k for k in have if k in up and up[k] != have[k]); old = sorted(set(up) - set(have))
open(H + "/s3-old-copies.txt", "w", encoding="utf-8", errors="surrogateescape").write("".join(k + "\n" for k in old))
print(f"In S3: {len(up):,}. Missing: {len(miss):,} {miss[:3]}. Wrong size: {len(size):,} {size[:3]}. Only in S3: {len(old):,} (listed in s3-old-copies.txt)")
if miss or size: sys.exit("Not complete yet. Run ./upload.sh again before you delete anything.")
print("Every file on the drive is in S3 with the right size.")

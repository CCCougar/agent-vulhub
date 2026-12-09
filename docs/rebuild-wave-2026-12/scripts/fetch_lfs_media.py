#!/usr/bin/env python3
"""Fetch LFS content via the media.githubusercontent.com endpoint, then verify."""
import hashlib, os, pathlib, subprocess, time

ENVS = ["agent-device/GHSA-M7Q5-6423-2MWQ","librechat/CVE-2026-31951","librechat/CVE-2026-54027",
        "mcp-memory-service/CVE-2026-33010","minds-platform/CVE-2026-73678","omnigent/CVE-2026-62674",
        "paperclip/CVE-2026-41208","siyuan/CVE-2026-82233"]
PROXY = "http://127.0.0.1:7890"
ROOT = pathlib.Path(".").resolve()

lfs = [l.split()[0] for l in pathlib.Path(".gitattributes").read_text().splitlines() if "filter=lfs" in l]

def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def pointer_oid(path):
    out = subprocess.run(["git", "show", "HEAD:" + path], capture_output=True, text=True).stdout
    for line in out.splitlines():
        if line.startswith("oid sha256:"):
            return line.split(":", 1)[1].strip()
    return None

for env in ENVS:
    files = [p for p in lfs if p.startswith("environments/" + env + "/")]
    print("##", env, len(files), "lfs files", flush=True)
    for p in files:
        path = ROOT / p
        oid = pointer_oid(p)
        if not oid:
            print("   no-oid", p, flush=True); continue
        if path.exists() and sha256(path) == oid:
            print("   already", p, flush=True); continue
        url = "https://media.githubusercontent.com/media/aicensus-labs/agent-vulhub/main/" + p
        tmp = "/tmp/lfs_dl.bin"
        ok = False
        for a in range(1, 7):
            r = subprocess.run(["curl", "-sS", "-L", "--max-time", "900", "-x", PROXY, "-o", tmp, url])
            if r.returncode != 0:
                r = subprocess.run(["curl", "-sS", "-L", "--max-time", "900", "-o", tmp, url])
            if r.returncode == 0 and os.path.exists(tmp) and sha256(tmp) == oid:
                ok = True; break
            time.sleep(3)
        if ok:
            with open(tmp, "rb") as src, open(path, "wb") as dst:
                dst.write(src.read())
            print("   OK", p, os.path.getsize(path), flush=True)
        else:
            print("   FAIL", p, flush=True)
print("FETCH_DONE", flush=True)

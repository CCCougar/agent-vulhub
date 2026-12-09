#!/usr/bin/env python3
"""Re-pin Debian security-pool .deb inputs whose URLs 404 to the current deb12 version."""
import hashlib, os, pathlib, re, subprocess, sys, urllib.parse
sys.path.insert(0, ".")
import tomllib
from runner.protocol import write_metadata

PROXY = "http://127.0.0.1:7890"
ENV = pathlib.Path("environments")
TARGETS = {
    "discourse/CVE-2026-27740": ["ca-certificates_20250419_deb12u1_all.deb",
                                  "libssl3_3.0.22-1_deb12u1_amd64.deb",
                                  "openssl_3.0.22-1_deb12u1_amd64.deb"],
    "weknora/CVE-2026-22687": ["postgres-05.deb", "postgres-10.deb", "postgres-11.deb"],
    "ai-engine-the-chatbot/CVE-2026-8719": [
        "libexpat1_2.5.0-1-deb12u3_amd64.deb",
        "php8.2-cli_8.2.33-1-deb12u1_amd64.deb", "php8.2-common_8.2.33-1-deb12u1_amd64.deb",
        "php8.2-curl_8.2.33-1-deb12u1_amd64.deb", "php8.2-gd_8.2.33-1-deb12u1_amd64.deb",
        "php8.2-mbstring_8.2.33-1-deb12u1_amd64.deb", "php8.2-opcache_8.2.33-1-deb12u1_amd64.deb",
        "php8.2-readline_8.2.33-1-deb12u1_amd64.deb", "php8.2-sqlite3_8.2.33-1-deb12u1_amd64.deb",
        "php8.2-xml_8.2.33-1-deb12u1_amd64.deb"],
}
APPLY = "--apply" in sys.argv

def curl(url, out=None):
    last = None
    for attempt in range(5):
        args = ["curl", "-sS", "-L", "--max-time", "300", "-x", PROXY]
        if out:
            args += ["-o", out]
        args += [url]
        r = subprocess.run(args, capture_output=True, text=True)
        if r.returncode == 0:
            return r
        args2 = [a for a in args if a not in ("-x", PROXY)]
        r = subprocess.run(args2, capture_output=True, text=True)
        if r.returncode == 0:
            return r
        last = r
    return last

def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def listing(dirurl):
    for _ in range(4):
        r = curl(dirurl)
        if r and r.stdout and ".deb" in r.stdout:
            return r.stdout
    return ""

def find_current(url):
    fn = urllib.parse.unquote(url.rsplit("/", 1)[-1])
    m = re.match(r"^(.+)_([^_]+)_([^_]+)\.deb$", fn)
    if not m:
        return None
    pkg, ver, arch = m.groups()
    dirurl = url.rsplit("/", 1)[0]
    text = listing(dirurl)
    cands = [urllib.parse.unquote(x) for x in re.findall(r'href="([^"]+\.deb)"', text)]
    match = [c for c in cands if c.startswith(pkg + "_") and c.endswith("_" + arch + ".deb") and "deb12" in c]
    if not match:
        return None
    match.sort()
    return dirurl + "/" + urllib.parse.quote(match[-1])

for env, names in TARGETS.items():
    mdpath = ENV / env / "metadata.toml"
    md = tomllib.loads(mdpath.read_text())
    print("#####", env, flush=True)
    changed = False
    for item in md["build"]["inputs"]:
        if item["name"] not in names:
            continue
        newurl = find_current(item["url"])
        if not newurl:
            print("   NOREMAP", item["name"], flush=True); continue
        tmp = "/tmp/newdep.deb"
        r = curl(newurl, tmp)
        if not r or r.returncode != 0 or not os.path.exists(tmp):
            print("   DOWNLOAD-FAIL", item["name"], newurl, flush=True); continue
        newsha = sha256(tmp)
        print("   OK %s -> %s  %s" % (item["name"], newurl.rsplit('/',1)[-1], newsha[:16]), flush=True)
        if APPLY:
            item["url"] = newurl; item["sha256"] = newsha; changed = True
    if APPLY and changed:
        write_metadata(mdpath, md)
        print("   WRITTEN", mdpath, flush=True)
print("APPLY" if APPLY else "DRY-RUN", flush=True)

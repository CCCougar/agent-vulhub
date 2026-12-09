#!/usr/bin/env python3
import tomllib, pathlib, subprocess
from concurrent.futures import ThreadPoolExecutor
envs = ["browse-mcp/CVE-2026-55557","discourse/CVE-2026-27740","obot/GHSA-XWMW-PRC4-V3CR","weknora/CVE-2026-22687","ai-engine-the-chatbot/CVE-2026-8719"]
tasks=[]
for e in envs:
    md=tomllib.loads(pathlib.Path("environments",e,"metadata.toml").read_text())
    for it in md.get("build",{}).get("inputs",[]):
        tasks.append((e,it["name"],it["url"],it.get("sha256","")))
print("testing", len(tasks), "urls", flush=True)
def check(t):
    e,n,u,s=t
    r=subprocess.run(["curl","-sS","-o","/dev/null","-w","%{http_code}","--max-time","10","-L",u],capture_output=True,text=True)
    return (e,n,u,s,r.stdout.strip())
bad=0
with ThreadPoolExecutor(max_workers=16) as ex:
    for e,n,u,s,code in ex.map(check, tasks):
        if code not in ("200","301","302"):
            bad+=1
            print("BADCODE=%s ENV=%s NAME=%s" % (code, e, n), flush=True)
            print("    URL=%s" % u, flush=True)
            print("    SHA=%s" % s, flush=True)
print("bad urls:", bad, flush=True)
print("DONE", flush=True)

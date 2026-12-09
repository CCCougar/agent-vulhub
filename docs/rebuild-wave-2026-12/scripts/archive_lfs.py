#!/usr/bin/env python3
import json, pathlib, subprocess
ENVS = ["agent-device/GHSA-M7Q5-6423-2MWQ","librechat/CVE-2026-31951","librechat/CVE-2026-54027",
        "mcp-memory-service/CVE-2026-33010","minds-platform/CVE-2026-73678","omnigent/CVE-2026-62674",
        "paperclip/CVE-2026-41208","siyuan/CVE-2026-82233"]
BASE = pathlib.Path("results/rebuild-plan/artifacts")
reports = {}
for p in BASE.rglob("report.json"):
    try: r = json.loads(p.read_text())
    except Exception: continue
    if r.get("environment_id") in ENVS and r.get("outcome") == "passed" and (r.get("rounds") or 0) >= 3:
        reports[r["environment_id"]] = p
for e in ENVS:
    p = reports.get(e)
    if not p:
        print("NO REPORT", e); continue
    r = subprocess.run(["python3","-m","runner","archive",e,"--report",str(p)], capture_output=True, text=True)
    msg = (r.stderr or r.stdout).strip().splitlines()[-1] if (r.stderr or r.stdout).strip() else ""
    print(("OK  " if r.returncode==0 else "FAIL"), e, "->", msg[:120])

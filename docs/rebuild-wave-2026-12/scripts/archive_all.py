#!/usr/bin/env python3
"""Archive all out-of-box CI reports locally with runner archive."""
import csv, json, pathlib, subprocess

BASE = pathlib.Path("results/rebuild-plan/artifacts")
OUT = pathlib.Path("results/rebuild-plan")

reports = {}
for p in BASE.rglob("report.json"):
    try:
        r = json.loads(p.read_text())
    except Exception:
        continue
    eid = r.get("environment_id")
    if not eid:
        continue
    if r.get("outcome") == "passed" and (r.get("rounds") or 0) >= 3:
        reports[eid] = p

rows = [r for r in csv.DictReader((OUT / "out-of-box.csv").open()) if r["status"] == "out-of-box"]
print("to archive:", len(rows), "reports found:", len(reports))

ok, fail, skip = [], [], []
for row in rows:
    eid = row["environment_id"]
    p = reports.get(eid)
    if p is None:
        skip.append((eid, "no passing report found")); continue
    r = subprocess.run(["python3", "-m", "runner", "archive", eid, "--report", str(p)],
                       capture_output=True, text=True)
    if r.returncode == 0:
        ok.append(eid)
    else:
        msg = (r.stderr or r.stdout).strip().splitlines()[-1] if (r.stderr or r.stdout).strip() else "unknown"
        if "already exists" in msg:
            ok.append(eid)
        else:
            fail.append((eid, msg[:180]))

print("archived:", len(ok), "failed:", len(fail), "skipped:", len(skip))
for eid, msg in fail:
    print("  FAIL", eid, "->", msg)
for eid, msg in skip:
    print("  SKIP", eid, "->", msg)
(OUT / "archive-results.json").write_text(json.dumps({"archived": ok, "failed": fail, "skipped": skip}, indent=2, ensure_ascii=False))

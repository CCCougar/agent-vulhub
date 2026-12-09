#!/usr/bin/env python3
"""Download any wave-environment artifacts that are missing locally, with retries."""
import json, pathlib, subprocess, sys, time

REPO = "CCCougar/agent-vulhub"
RUNS = ["48224028826", "48224535149", "48224512424", "48224524108"]
ART = pathlib.Path("results/rebuild-plan/artifacts")
WAVE = pathlib.Path(".github/agent-poc-rebuild-wave-20261011.json")

wave = [e["environment_id"] for e in json.loads(WAVE.read_text())["environments"]]

def have_reports():
    s = set()
    for p in ART.rglob("report.json"):
        try:
            s.add(json.loads(p.read_text())["environment_id"])
        except Exception:
            pass
    return s

have = have_reports()
missing = [e for e in wave if e not in have]
print("missing before:", len(missing))

# artifact name index
idx = {}
for run in RUNS:
    out = subprocess.run(["gh", "api", "--paginate",
                          f"repos/{REPO}/actions/runs/{run}/artifacts",
                          "--jq", ".artifacts[].name"],
                         capture_output=True, text=True).stdout
    for name in out.splitlines():
        name = name.strip()
        if name:
            idx[name] = run

def slug(e):
    return e.replace("/", "--")

downloaded = 0
still = []
for e in missing:
    target = None
    for run in RUNS:
        cand = "mechanism-%s-%s" % (run, slug(e))
        if cand in idx:
            target = (run, cand)
            break
    if target is None:
        still.append(e)
        continue
    run, name = target
    ok = False
    for attempt in range(4):
        r = subprocess.run(["gh", "run", "download", run, "-R", REPO, "-n", name, "-D", str(ART / run)],
                           capture_output=True, text=True)
        if r.returncode == 0 and r.stdout.find("no valid artifacts") == -1:
            ok = True
            break
        time.sleep(3)
    if ok:
        downloaded += 1
        print("downloaded:", e)
    else:
        still.append(e)
        print("FAILED download:", e)

print("downloaded:", downloaded, "still missing:", len(still))
for e in still:
    print("  STILL", e)

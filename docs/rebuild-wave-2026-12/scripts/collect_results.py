#!/usr/bin/env python3
"""Collect reproduce-wave artifacts into an out-of-the-box status report.

Usage:
  gh run download <run-id> -R CCCougar/agent-vulhub -D results/rebuild-plan/artifacts/<run-id>
  python3 results/rebuild-plan/collect_results.py --artifacts results/rebuild-plan/artifacts --out results/rebuild-plan
"""
import argparse, csv, json, pathlib, re, sys

DEFAULT_WAVE = ".github/agent-poc-rebuild-wave-20261011.json"

def load_wave(path):
    data = json.loads(pathlib.Path(path).read_text())
    return [e["environment_id"] for e in data["environments"]]

def find_reports(root):
    """Return {environment_id: (report_dict, path)} keeping the latest finished_at."""
    best = {}
    for p in pathlib.Path(root).rglob("report.json"):
        try:
            r = json.loads(p.read_text())
        except Exception:
            continue
        eid = r.get("environment_id")
        if not eid:
            continue
        prev = best.get(eid)
        if prev is None or str(r.get("finished_at", "")) >= str(prev[0].get("finished_at", "")):
            best[eid] = (r, p)
    return best

def checks_of(case):
    out = []
    for chk in (case.get("checks") or []):
        if isinstance(chk, dict):
            out.append((chk.get("id"), bool(chk.get("passed")), str(chk.get("reason", ""))[:200]))
    return out

def summarize(r):
    cases = r.get("cases") or []
    rounds = r.get("rounds") or 0
    complete = rounds >= 3 and len(cases) == rounds * 4
    passed = r.get("outcome") == "passed" and complete
    bad = []
    for c in cases:
        for cid, ok, why in checks_of(c):
            if not ok:
                bad.append("%s:%s" % (c.get("case_id", "?"), cid))
    reason = ""
    if r.get("failure"):
        f = r["failure"]
        reason = "%s/%s: %s" % (f.get("phase", "?"), f.get("status", "?"), str(f.get("actual", ""))[:200])
    elif bad:
        reason = "failed checks: " + ", ".join(bad[:6])
    return passed, complete, rounds, len(cases), reason

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--artifacts", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--wave", default=DEFAULT_WAVE)
    args = ap.parse_args()

    wave = load_wave(args.wave)
    reports = find_reports(args.artifacts)
    out = pathlib.Path(args.out); out.mkdir(parents=True, exist_ok=True)

    rows = []
    n_pass = n_fail = n_missing = 0
    for eid in wave:
        if eid not in reports:
            rows.append({"environment_id": eid, "status": "not-run", "outcome": "", "rounds": "", "cases": "", "reason": ""})
            n_missing += 1
            continue
        r, p = reports[eid]
        passed, complete, rounds, nc, reason = summarize(r)
        status = "out-of-box" if passed else "failed"
        if passed: n_pass += 1
        else: n_fail += 1
        rows.append({"environment_id": eid, "status": status, "outcome": r.get("outcome", ""),
                     "rounds": rounds, "cases": nc, "reason": reason})

    cols = ["environment_id", "status", "outcome", "rounds", "cases", "reason"]
    with (out / "out-of-box.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader()
        for row in rows: w.writerow(row)

    lines = ["# Out-of-the-box status", "",
             "- out-of-box (3 rounds x 4 cases all passed): %d" % n_pass,
             "- failed: %d" % n_fail,
             "- not-run: %d" % n_missing, "",
             "| environment | status | rounds | cases | reason |",
             "| --- | --- | ---: | ---: | --- |"]
    for row in rows:
        lines.append("| %s | %s | %s | %s | %s |" % (row["environment_id"], row["status"], row["rounds"], row["cases"], row["reason"].replace("|", "/")))
    (out / "out-of-box.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    print("wave: %d | out-of-box: %d | failed: %d | not-run: %d" % (len(wave), n_pass, n_fail, n_missing))
    print("wrote", out / "out-of-box.csv", "and", out / "out-of-box.md")
    for row in rows:
        if row["status"] == "failed":
            print("  FAIL", row["environment_id"], "->", row["reason"][:140])

if __name__ == "__main__":
    main()

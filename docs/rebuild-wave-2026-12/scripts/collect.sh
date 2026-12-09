#!/usr/bin/env bash
# Download completed reproduce-wave artifacts and regenerate the out-of-box report.
set -uo pipefail
REPO="CCCougar/agent-vulhub"
DEST="results/rebuild-plan/artifacts"
mkdir -p "$DEST"

# completed wave runs only
mapfile -t RUNS < <(gh run list -R "$REPO" --workflow reproduce-wave.yml --limit 20 \
  --json databaseId,status --jq '.[] | select(.status=="completed") | .databaseId')
if [ "${#RUNS[@]}" -eq 0 ]; then
  echo "no completed wave runs yet"
else
  for id in "${RUNS[@]}"; do
    echo "== downloading run $id =="
    gh run download "$id" -R "$REPO" -D "$DEST/$id" 2>&1 | tail -2
  done
fi

python3 results/rebuild-plan/collect_results.py --artifacts "$DEST" --out results/rebuild-plan

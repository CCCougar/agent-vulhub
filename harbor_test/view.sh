#!/bin/bash
# 启动 Harbor 本地 web viewer（detached，关终端/结束会话后仍存活）。
#
#   harbor_test/view.sh                 # 自动选 harbor_test/results 下最新的、含 job 的 run 目录
#   harbor_test/view.sh <run 目录>      # 指定某个 run 目录（= harbor run -o 的那个目录）
#   harbor_test/view.sh --stop          # 停掉当前端口的 viewer
#   PORT=9000 harbor_test/view.sh       # 换端口（默认 8080）
#
# viewer 要求传入目录的直接子目录就是 job（含 config.json/result.json），
# 传 harbor_test/results 这一层会报 "Could not auto-detect folder type"。
set -euo pipefail

SELF_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SELF_DIR/.." && pwd)"
RESULTS="$SELF_DIR/results"
PORT="${PORT:-8080}"
LOG="$RESULTS/.viewer-$PORT.log"

if command -v harbor >/dev/null 2>&1; then
  HARBOR="$(command -v harbor)"
elif [ -x "$REPO_ROOT/.venv/bin/harbor" ]; then
  HARBOR="$REPO_ROOT/.venv/bin/harbor"
else
  echo "error: harbor not found on PATH nor at $REPO_ROOT/.venv/bin/harbor" >&2
  exit 1
fi

# 当前端口的监听者 pid（不用 pkill -f，那个模式会匹配到调用者自己的命令行）
viewer_pid() {
  ss -ltnp 2>/dev/null | sed -n "s/.*:$PORT .*pid=\([0-9]*\).*/\1/p" | head -1
}

if [ "${1:-}" = "--stop" ]; then
  pid="$(viewer_pid)"
  if [ -z "$pid" ]; then echo "no viewer on port $PORT"; exit 0; fi
  kill "$pid" && echo "stopped viewer pid=$pid (port $PORT)"
  exit 0
fi

# 默认挑最新的 run 目录：其直接子目录里存在 config.json
newest_run() {
  local d
  for d in $(ls -1dt "$RESULTS"/*/ 2>/dev/null); do
    if find "$d" -mindepth 2 -maxdepth 2 -name config.json -print -quit 2>/dev/null | grep -q .; then
      printf '%s\n' "${d%/}"
      return 0
    fi
  done
  return 1
}

if [ -n "${1:-}" ]; then
  RUN="$(cd "$1" && pwd)"
else
  RUN="$(newest_run)" || { echo "error: no run directory with jobs under $RESULTS" >&2; exit 1; }
fi

if [ ! -d "$RUN" ]; then echo "error: not a directory: $RUN" >&2; exit 1; fi

if [ -n "$(viewer_pid)" ]; then
  echo "viewer already running on port $PORT (pid $(viewer_pid)); use --stop first" >&2
  exit 1
fi

mkdir -p "$RESULTS"
setsid nohup "$HARBOR" view "$RUN" --host 127.0.0.1 --port "$PORT" > "$LOG" 2>&1 < /dev/null &
disown 2>/dev/null || true

for _ in $(seq 1 30); do
  sleep 1
  if [ -n "$(viewer_pid)" ]; then
    echo "Harbor viewer: http://127.0.0.1:$PORT  (run root: $RUN)"
    echo "log: $LOG"
    exit 0
  fi
done

echo "error: viewer failed to start; see $LOG" >&2
tail -20 "$LOG" >&2 || true
exit 1

#!/usr/bin/env bash
# macOS / Linux counterpart of scripts/stop.ps1.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p .local
touch .local/development.stop
running=1
for _ in $(seq 30); do
  if ! (exec 3<>/dev/tcp/127.0.0.1/8443) 2>/dev/null; then
    running=0
    break
  fi
  sleep 0.25
done
[ "$running" = 0 ] || { echo "API still running. Database shutdown cancelled." >&2; exit 1; }
.venv/bin/python scripts/local.py stop-db || { echo "Could not stop the dedicated database." >&2; exit 1; }
echo "MASARA OS stopped."

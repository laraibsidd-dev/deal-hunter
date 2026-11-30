#!/usr/bin/env bash
# Triggered by cron every 2 hours. Runs the pipeline in a one-shot container.
set -euo pipefail

cd /opt/deal-hunter

echo "=== [$(date)] deal-hunter cron start ==="
exec 9>.ingest.lock
if ! flock -n 9; then
    echo "Skipping ingest because a cycle is already running"
    exit 0
fi
compose=(docker compose)
if [[ -f .release.env ]]; then
    compose+=(--env-file .release.env)
fi
"${compose[@]}" run --rm --no-deps -T run
echo "=== [$(date)] deal-hunter cron end ==="

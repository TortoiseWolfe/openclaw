#!/usr/bin/env bash
# One tested place for the stream-push-run `docker run`.
# The token file path given to the container MUST be a path inside the container
# (under the mount destination /home/node/.openclaw), never the host path.
# Usage: run_container.sh [--print]
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OPENCLAW_DIR="${OPENCLAW_DIR:-$HOME/.openclaw}"
ENV_FILE="$OPENCLAW_DIR/turtlewolfe.env"

if [ ! -r "$ENV_FILE" ]; then
  echo "token file not found or unreadable: $ENV_FILE" >&2
  exit 2
fi

args=(
  run -d
  --name stream-push-run
  --restart unless-stopped
  --user "$(id -u):$(id -g)"
  -w /w
  -e HOME=/home/node
  -e OPENCLAW_TWITCH_ENV_FILE=/home/node/.openclaw/turtlewolfe.env
  -e TZ=America/New_York
  -v "$OPENCLAW_DIR:/home/node/.openclaw"
  -v "$HERE:/w:ro"
  python:3.12
  python -u stream_push.py run
)

if [ "${1:-}" = "--print" ]; then
  printf '%s\n' "${args[@]}"
  exit 0
fi

timeout 30 docker rm -f stream-push-run >/dev/null 2>&1 || true
exec timeout 120 docker "${args[@]}"

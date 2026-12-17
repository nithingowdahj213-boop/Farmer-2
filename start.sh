#!/usr/bin/env bash
set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PORT="${1:-8500}"
exec python3 "$SCRIPT_DIR/main.py" --host 0.0.0.0 --port "$PORT"

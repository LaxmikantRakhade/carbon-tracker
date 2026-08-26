#!/usr/bin/env bash
# Greenline Full-Stack Startup Script
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$SCRIPT_DIR/greenline-backend"

echo "========================================================"
echo "  🌿 Launching Greenline Full-Stack Web Application"
echo "========================================================"

if [ -f "$BACKEND_DIR/.venv/bin/python" ]; then
    PYTHON_CMD="$BACKEND_DIR/.venv/bin/python"
else
    PYTHON_CMD="python3"
fi

exec "$PYTHON_CMD" "$SCRIPT_DIR/run.py" "$@"

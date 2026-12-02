#!/bin/bash
set -e

# Install system-wide shortcuts and icons for Antigravity applications.
# Delegates to update.py --shortcuts-only to avoid duplicating logic.

if [ "$EUID" -ne 0 ]; then
  echo "Please run this script with sudo or as root." >&2
  exit 1
fi

SCRIPT_DIR="$( cd -P "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

if [ -f "$SCRIPT_DIR/../update.py" ]; then
  UPDATE_PY="$( cd "$SCRIPT_DIR/.." && pwd )/update.py"
elif [ -f "/usr/local/share/agy-updater/update.py" ]; then
  UPDATE_PY="/usr/local/share/agy-updater/update.py"
elif [ -f "/usr/share/agy-updater/update.py" ]; then
  UPDATE_PY="/usr/share/agy-updater/update.py"
else
  echo "Error: update.py not found!" >&2
  exit 1
fi

exec python3 "$UPDATE_PY" --shortcuts-only --no-banner "$@"

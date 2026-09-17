#!/bin/bash
# Google Antigravity Application Updater for Linux
# This script is a wrapper for the Python updater.

# Ensure the script runs from its directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Check if we need root access
NEEDS_SUDO=true
for arg in "$@"; do
  if [ "$arg" = "-c" ] || [ "$arg" = "--check" ] || [ "$arg" = "-h" ] || [ "$arg" = "--help" ] || [ "$arg" = "-v" ] || [ "$arg" = "--version" ]; then
    NEEDS_SUDO=false
  fi
done

if [ "$NEEDS_SUDO" = true ] && [ "$EUID" -ne 0 ]; then
  echo "This script must be run as root to install updates. Restarting with sudo..."
  exec sudo python3 "$SCRIPT_DIR/update.py" "$@"
else
  python3 "$SCRIPT_DIR/update.py" "$@"
fi

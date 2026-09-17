#!/bin/bash
set -e

# Installer for agy-updater
# Can be run locally: sudo ./install.sh
# Or via curl: curl -fsSL https://raw.githubusercontent.com/cbcaporusso/agy-updater/main/install.sh | sudo bash

if [ "$EUID" -ne 0 ]; then
  echo "Error: Please run this installer with sudo or as root." >&2
  exit 1
fi

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

if [ -f "$SCRIPT_DIR/Makefile" ]; then
  echo "Installing agy-updater locally..."
  make -C "$SCRIPT_DIR" install
else
  echo "Installing agy-updater from repository..."
  TMP_DIR="$(mktemp -d)"
  git clone --depth 1 https://github.com/cbcaporusso/agy-updater.git "$TMP_DIR"
  make -C "$TMP_DIR" install
  rm -rf "$TMP_DIR"
fi

echo ""
echo "Installation complete! You can now run:"
echo "  agy-updater --check   # Check for updates"
echo "  sudo agy-updater      # Install or upgrade Antigravity"

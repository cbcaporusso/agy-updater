#!/bin/bash
set -e

# Compatibility wrapper for agy-updater
SCRIPT_DIR="$( cd -P "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
exec "$SCRIPT_DIR/bin/agy-updater" "$@"

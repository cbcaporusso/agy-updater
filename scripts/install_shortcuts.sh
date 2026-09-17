#!/bin/bash
# Install system-wide shortcuts and icons for Antigravity applications

if [ "$EUID" -ne 0 ]; then
  echo "Please run this script with sudo or as root."
  exit 1
fi

REPO_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )/.." && pwd )"
ASSETS_DIR="${ASSETS_DIR:-$REPO_DIR/assets}"
if [ ! -d "$ASSETS_DIR" ] && [ -d "/usr/local/share/agy-updater/assets" ]; then
  ASSETS_DIR="/usr/local/share/agy-updater/assets"
fi

DESKTOP_DIR="$ASSETS_DIR/desktop"
ICONS_DIR="$ASSETS_DIR/icons"
[ -d "$DESKTOP_DIR" ] || DESKTOP_DIR="$ASSETS_DIR"
[ -d "$ICONS_DIR" ] || ICONS_DIR="$ASSETS_DIR"

echo "Copying desktop entry files..."
[ -f "$DESKTOP_DIR/antigravity-ide.desktop" ] && cp "$DESKTOP_DIR/antigravity-ide.desktop" /usr/share/applications/
[ -f "$DESKTOP_DIR/antigravity-x86.desktop" ] && cp "$DESKTOP_DIR/antigravity-x86.desktop" /usr/share/applications/
[ -f "$DESKTOP_DIR/antigravity.desktop" ] && cp "$DESKTOP_DIR/antigravity.desktop" /usr/share/applications/

echo "Copying icons to /usr/share/pixmaps..."
[ -f "$ICONS_DIR/antigravity-ide.png" ] && cp "$ICONS_DIR/antigravity-ide.png" /usr/share/pixmaps/
[ -f "$ICONS_DIR/antigravity-x86.png" ] && cp "$ICONS_DIR/antigravity-x86.png" /usr/share/pixmaps/
[ -f "$ICONS_DIR/antigravity.png" ] && cp "$ICONS_DIR/antigravity.png" /usr/share/pixmaps/

echo "Patching launcher script for GPU stability..."
python3 -c "
path = '/opt/antigravity-ide/bin/antigravity-ide'
import os
if os.path.exists(path):
    with open(path, 'r') as f:
        content = f.read()
    modified = False
    if 'export LIBVA_DRIVER_NAME=none' not in content:
        content = content.replace('#!/usr/bin/env sh', '#!/usr/bin/env sh\nexport LIBVA_DRIVER_NAME=none')
        modified = True
    old_line = 'ELECTRON_RUN_AS_NODE=1 \"\$ELECTRON\" \"\$CLI\" \"\$@\"'
    new_line = 'ELECTRON_RUN_AS_NODE=1 \"\$ELECTRON\" \"\$CLI\" --disable-features=VaapiVideoDecoder \"\$@\"'
    if new_line in content:
        content = content.replace(new_line, old_line)
        modified = True
    if modified:
        with open(path, 'w') as f:
            f.write(content)
"

echo "Creating launcher wrapper for Antigravity x86..."
if [ -d /opt/Antigravity-x64 ]; then
  cat << 'EOF' > /opt/Antigravity-x64/antigravity-launcher
#!/usr/bin/env sh
export LIBVA_DRIVER_NAME=none

if [ -t 1 ]; then
    # Run in background and detach so terminal remains usable
    "/opt/Antigravity-x64/antigravity" "$@" >/dev/null 2>&1 &
else
    # Run in foreground (e.g. from desktop entry)
    exec "/opt/Antigravity-x64/antigravity" "$@"
fi
EOF
  chmod +x /opt/Antigravity-x64/antigravity-launcher
fi

echo "Creating symbolic links in /usr/local/bin..."
ln -sf /opt/antigravity-ide/bin/antigravity-ide /usr/local/bin/antigravity-ide
ln -sf /opt/Antigravity-x64/antigravity-launcher /usr/local/bin/antigravity-x86
ln -sf /opt/Antigravity-x64/antigravity-launcher /usr/local/bin/antigravity

if command -v desktop-file-validate >/dev/null 2>&1; then
  echo "Validating desktop files..."
  [ -f /usr/share/applications/antigravity-ide.desktop ] && desktop-file-validate /usr/share/applications/antigravity-ide.desktop || true
  [ -f /usr/share/applications/antigravity-x86.desktop ] && desktop-file-validate /usr/share/applications/antigravity-x86.desktop || true
  [ -f /usr/share/applications/antigravity.desktop ] && desktop-file-validate /usr/share/applications/antigravity.desktop || true
fi

if command -v update-desktop-database >/dev/null 2>&1; then
  echo "Refreshing desktop database..."
  update-desktop-database /usr/share/applications || true
fi
touch /usr/share/applications 2>/dev/null || true
touch /usr/share/pixmaps 2>/dev/null || true

echo "System-wide shortcuts and icons installed successfully!"

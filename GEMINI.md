# Antigravity Linux Updater (agy-updater)

The Google Antigravity IDE and x86 application are distributed on Linux as standalone tarballs.

Updating tarballs manually is cumbersome. The goal of this application is to automate the entire update workflow and configure global desktop integration:
- Manages applications located in `/opt` (`/opt/antigravity-ide` and `/opt/Antigravity-x64`).
- Automatically installs FreeDesktop `.desktop` files into `/usr/share/applications` and icons into `/usr/share/pixmaps`.
- Automatically provisions system-wide CLI symlinks in `/usr/local/bin`.
- Applies stability patches (e.g., `LIBVA_DRIVER_NAME=none` to prevent Nvidia GPU crashes on exit).

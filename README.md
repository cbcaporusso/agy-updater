# agy-updater

[![CI](https://github.com/cbcaporusso/agy-updater/actions/workflows/ci.yml/badge.svg)](https://github.com/cbcaporusso/agy-updater/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Platform: Linux](https://img.shields.io/badge/Platform-Linux%20x86__64-orange.svg)]()
[![Python: 3.6+](https://img.shields.io/badge/Python-3.6%2B-green.svg)]()

> Fast, automated installer, updater, and system desktop integrator for **Google Antigravity** & **Antigravity IDE** on Linux.

```text
┌─────────────────────────────────────────────────────────────┐
│   agy-updater v1.0.0 - Google Antigravity Linux Manager   │
└─────────────────────────────────────────────────────────────┘
[*] Checking for Antigravity IDE updates...
[✓] Antigravity IDE: 2.5.5 (Up to Date)
[*] Checking for Antigravity x86 updates...
[✓] Antigravity x86: 2.14.0 (Up to Date)
```

---

## 📖 Why agy-updater?

Google provides Linux builds for the **Antigravity IDE** and **Antigravity x86 App** as standalone tarball archives rather than native distribution packages (`.deb` or `.rpm`).

Manually updating requires repeatedly downloading archives, unpacking them to `/opt`, setting proper sandbox permissions, creating launcher scripts, generating desktop entries, and setting up icons. Furthermore, on systems with dedicated GPUs (especially Nvidia), missing driver workarounds can cause VA-API video decoder crashes when exiting the application.

**`agy-updater`** automates this entire lifecycle:
- 🔄 **Checks Google's official update endpoints** for both the IDE and the x86 App.
- 📦 **Performs clean, atomic updates** in `/opt/antigravity-ide` and `/opt/Antigravity-x64`.
- 🔒 **Sets correct permissions** including setuid root for `chrome-sandbox`.
- 🖥️ **Installs FreeDesktop shortcuts** (`.desktop`) and icons (`/usr/share/pixmaps`).
- ⚡ **Exposes global CLI commands** in `/usr/local/bin` (`antigravity`, `antigravity-ide`).
- 🛠️ **Patches GPU driver flags** (`LIBVA_DRIVER_NAME=none`) to avoid Nvidia exit crashes.

---

## ✨ Features

- **Automated Detection**: Compares local installation metadata directly against upstream Google manifests.
- **System-Wide Integration**: Full desktop environment menu integration for GNOME, KDE Plasma, XFCE, etc.
- **Root-Safe Check Mode**: Non-privileged users can check for updates using `--check` without entering `sudo`.
- **Selective Updating**: Options to update only the IDE (`--ide-only`) or only the x86 App (`--x86-only`).
- **Headless / Automation Ready**: Pass `-y` / `--yes` to automate runs via crontab or systemd timers.
- **Production-Grade Standard**: Includes `Makefile` for standard `make install` / `make uninstall`.

---

## 📋 Requirements

- Linux (x86_64)
- Python 3.6 or higher
- Standard tools: `tar`, `desktop-file-utils`
- `sudo` privileges for installation (check mode `--check` runs without root)

---

## 🚀 Installation

### Option A: Install system-wide (Recommended)

Clone the repository and install `agy-updater` globally into `/usr/local/bin`:

```bash
git clone https://github.com/cbcaporusso/agy-updater.git
cd agy-updater
sudo make install
```

Once installed, you can run `agy-updater` from anywhere:

```bash
# Check for updates (no sudo required)
agy-updater --check

# Install or upgrade
sudo agy-updater
```

To remove the installation:
```bash
sudo make uninstall
```

---

### Option B: Run directly from the repository

If you prefer not to install anything globally, you can run directly from the cloned folder:

```bash
git clone https://github.com/cbcaporusso/agy-updater.git
cd agy-updater

# Check updates
./bin/agy-updater --check

# Run update (will prompt for sudo if needed)
./bin/agy-updater
```

---

## ⚙️ Command-Line Options

```text
usage: agy-updater [-h] [-v] [-c] [-y] [--ide-only] [--x86-only] [--force]
                   [--shortcuts-only] [--no-banner]

options:
  -h, --help        Show this help message and exit
  -v, --version     Show program's version number and exit
  -c, --check       Check for updates without installing (no root required)
  -y, --yes         Answer yes to all confirmation prompts (headless mode)
  --ide-only        Only check and update Antigravity IDE
  --x86-only        Only check and update Antigravity x86 App
  --force           Force reinstall/update even if version matches
  --shortcuts-only  Only install or refresh desktop shortcuts and icons
  --no-banner       Suppress the startup ASCII banner
```

### Common Examples

**Check for updates silently in scripts:**
```bash
agy-updater --check --no-banner
```

**Non-interactive upgrade (ideal for cron or automation):**
```bash
sudo agy-updater -y
```

**Repair broken desktop shortcuts or icons:**
```bash
sudo agy-updater --shortcuts-only
```

---

## ⏰ Automated Periodic Checks (Cron Example)

To check and apply updates automatically every Monday at 9:00 AM, add the following to your root crontab (`sudo crontab -e`):

```cron
0 9 * * 1 /usr/local/bin/agy-updater -y --no-banner >> /var/log/agy-updater.log 2>&1
```

---

## 📂 Project Structure

```text
agy-updater/
├── assets/
│   ├── desktop/                # FreeDesktop .desktop entry specifications
│   │   ├── antigravity-ide.desktop
│   │   ├── antigravity-x86.desktop
│   │   └── antigravity.desktop
│   └── icons/                  # High-resolution application icons
│       ├── antigravity-ide.png
│       ├── antigravity-x86.png
│       ├── antigravity.png
│       └── antigravity_logo.png
├── bin/
│   └── agy-updater             # CLI executable entrypoint
├── scripts/
│   ├── extract_logo.py         # Extracts PNG icon from installed SVG
│   └── install_shortcuts.sh    # Standalone shortcut installation script
├── .github/
│   └── workflows/
│       └── ci.yml              # GitHub Actions CI validation workflow
├── Makefile                    # Standard Linux install / uninstall / validate
├── install.sh                  # One-step installer script
├── update.py                   # Main updater logic
├── update.sh                   # Compatibility bash wrapper
├── CONTRIBUTING.md             # Community contribution guidelines
├── LICENSE                     # MIT License
└── README.md                   # Project documentation
```

---

## 🤝 Contributing

Contributions and issue reports are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) for details on development and validation using `make validate`.

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).

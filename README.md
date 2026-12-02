<div align="center">
  <img src="assets/icons/antigravity_logo.png" alt="Google Antigravity Logo" width="96" />

  <h1>agy-updater</h1>

  <p>
    <strong>Automated installer, updater, and Linux desktop integrator for Google Antigravity IDE &amp; Antigravity App.</strong>
  </p>

  <p>
    <a href="https://github.com/cbcaporusso/agy-updater/actions/workflows/ci.yml">
      <img src="https://img.shields.io/github/actions/workflow/status/cbcaporusso/agy-updater/ci.yml?style=flat-square&amp;label=CI" alt="CI Status" height="20" />
    </a>
    <a href="LICENSE">
      <img src="https://img.shields.io/badge/License-MIT-blue.svg?style=flat-square" alt="License: MIT" height="20" />
    </a>
    <img src="https://img.shields.io/badge/Platform-Linux%20x86__64-orange.svg?style=flat-square" alt="Platform: Linux x86_64" height="20" />
    <img src="https://img.shields.io/badge/Python-3.6%2B%20(stdlib%20only)-3776AB.svg?style=flat-square&amp;logo=python&amp;logoColor=white" alt="Python 3.6+ stdlib only" height="20" />
  </p>

  <p>
    <a href="#-the-problem--goal">Goal</a> &middot;
    <a href="#-quick-start">Quick Start</a> &middot;
    <a href="#-cli-reference">CLI Reference</a> &middot;
    <a href="#-system-footprint">System Footprint</a> &middot;
    <a href="#-automation">Automation</a> &middot;
    <a href="#-contributing">Contributing</a>
  </p>
</div>

<p align="center">
  <img src="assets/demo.gif" alt="agy-updater terminal demo" width="800" />
</p>

---

## 🎯 The Problem & Goal

Google distributes Linux builds of **Antigravity IDE** and the **Antigravity Desktop App (x86_64)** as standalone `.tar.gz` archives rather than native `.deb` or `.rpm` packages.

Updating them manually on every release is tedious and error-prone: downloading archives, extracting into `/opt`, fixing `chrome-sandbox` setuid permissions, recreating `.desktop` launchers and icons, refreshing CLI symlinks, and re-applying GPU workarounds.

**`agy-updater` turns that entire lifecycle into a single command** — with zero third-party Python dependencies (standard library only):

| Capability | What `agy-updater` does automatically |
| :--- | :--- |
| **Upstream Version Checks** | Queries Google's official update endpoints and compares them against local `product.json` and `app.asar` metadata. |
| **Clean `/opt` Installations** | Downloads, extracts, and replaces `/opt/antigravity-ide` and `/opt/Antigravity-x64` cleanly in place. |
| **Sandbox Permissions** | Configures `root:root` ownership and `4755` setuid permissions on `chrome-sandbox`. |
| **Desktop Integration** | Installs validated FreeDesktop `.desktop` entries and high-res icons for GNOME, KDE Plasma, XFCE, and other DEs. |
| **Global CLI Commands** | Provisions `/usr/local/bin` symlinks (`antigravity`, `antigravity-x86`, `antigravity-ide`) with terminal-detached launching. |
| **Nvidia / GPU Stability** | Automatically patches launchers with `LIBVA_DRIVER_NAME=none` to prevent VA-API video decoder crashes on exit. |

---

## 🚀 Quick Start

### Requirements

- **OS:** Linux (`x86_64`)
- **Runtime:** Python 3.6+ (no `pip` packages required)
- **System tools:** `tar`, `desktop-file-utils` *(optional, used to validate `.desktop` files and refresh caches)*

### Install

Choose your preferred installation method:

#### Option 1 — One-line installer *(fastest)*

```bash
curl -fsSL https://raw.githubusercontent.com/cbcaporusso/agy-updater/main/install.sh | sudo bash
```

#### Option 2 — Clone & install with `make`

```bash
git clone https://github.com/cbcaporusso/agy-updater.git
cd agy-updater
sudo make install
```

#### Option 3 — Run without installing globally

```bash
git clone https://github.com/cbcaporusso/agy-updater.git
cd agy-updater
./bin/agy-updater --check
```

### Basic Usage

```bash
# Check for available updates (no sudo required)
agy-updater --check

# Install or upgrade both Antigravity IDE and Antigravity App
agy-updater
```

> [!NOTE]
> Read-only commands (`--check`, `--help`, `--version`) run without root privileges. When installing updates or repairing shortcuts, the `agy-updater` wrapper automatically elevates via `sudo` if needed.

---

## ⚙️ CLI Reference

```text
agy-updater [OPTIONS]
```

| Flag | Description | Requires `sudo` |
| :--- | :--- | :---: |
| `-c`, `--check` | Check local vs. upstream versions without modifying the system | No |
| `-y`, `--yes` | Skip confirmation prompts (non-interactive / headless mode) | Yes |
| `--ide-only` | Check and update **Antigravity IDE** only | Yes* |
| `--x86-only` | Check and update **Antigravity x86 App** only | Yes* |
| `--force` | Force reinstall even if the installed version is already up to date | Yes |
| `--shortcuts-only` | Reinstall or repair `.desktop` entries, icons, symlinks, and GPU patches | Yes |
| `--no-banner` | Suppress the ASCII startup banner (ideal for logs and cron) | — |
| `-v`, `--version` | Show `agy-updater` version and exit | No |
| `-h`, `--help` | Show help message and exit | No |

*\*When combined with `--check`, no `sudo` is required.*

### Common Recipes

```bash
# Silent update check for scripts or status bars
agy-updater --check --no-banner

# Unattended upgrade of both apps
sudo agy-updater -y --no-banner

# Update only the IDE, even if versions match
sudo agy-updater --ide-only --force

# Repair missing application menu icons or broken symlinks
sudo agy-updater --shortcuts-only
```

---

## 🗂️ System Footprint

Transparency matters for tools that run with `sudo`. Here is every path `agy-updater` creates or manages:

| Component | Path |
| :--- | :--- |
| **Updater CLI & Assets** *(via `make install`)* | `/usr/local/bin/agy-updater`, `/usr/local/share/agy-updater/` |
| **Antigravity IDE** | `/opt/antigravity-ide/` |
| **Antigravity x86 App** | `/opt/Antigravity-x64/` |
| **Global CLI Symlinks** | `/usr/local/bin/antigravity-ide`, `/usr/local/bin/antigravity`, `/usr/local/bin/antigravity-x86` |
| **Desktop Entries** | `/usr/share/applications/antigravity-ide.desktop`, `/usr/share/applications/antigravity.desktop` |
| **Application Icons** | `/usr/share/pixmaps/antigravity-ide.png`, `/usr/share/pixmaps/antigravity.png` |

> [!TIP]
> Launching `antigravity` from an interactive terminal automatically detaches the GUI process in the background so your shell prompt stays free, while launching from a `.desktop` menu runs normally in foreground.

---

## ⏰ Automation

Keep Antigravity up to date automatically in the background using **systemd** or **cron**.

<details>
<summary><strong>Option A: systemd timer (Recommended on modern Linux)</strong></summary>

Create `/etc/systemd/system/agy-updater.service`:

```ini
[Unit]
Description=Update Google Antigravity IDE and App
After=network-online.target
Wants=network-online.target

[Service]
Type=oneshot
ExecStart=/usr/local/bin/agy-updater -y --no-banner
```

Create `/etc/systemd/system/agy-updater.timer`:

```ini
[Unit]
Description=Weekly Google Antigravity update check

[Timer]
OnCalendar=Mon *-*-* 09:00:00
Persistent=true

[Install]
WantedBy=timers.target
```

Enable and start the timer:

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now agy-updater.timer
```

</details>

<details>
<summary><strong>Option B: Cron job</strong></summary>

Edit root's crontab (`sudo crontab -e`) to check and upgrade every Monday at 09:00:

```cron
0 9 * * 1 /usr/local/bin/agy-updater -y --no-banner >> /var/log/agy-updater.log 2>&1
```

</details>

---

## 🛠️ Troubleshooting & FAQ

<details>
<summary><strong>Why does agy-updater set <code>LIBVA_DRIVER_NAME=none</code>?</strong></summary>

On Linux systems with dedicated GPUs (especially Nvidia), Electron's VA-API video decoder can trigger segmentation faults or core dumps when closing the application. Setting `LIBVA_DRIVER_NAME=none` in the launcher wrappers prevents these exit crashes without affecting normal IDE or app functionality.

</details>

<details>
<summary><strong>Desktop shortcuts or icons are missing after a system update</strong></summary>

Run the shortcut repair command to reinstall `.desktop` entries, icons, symlinks, and refresh the desktop database:

```bash
sudo agy-updater --shortcuts-only
```

</details>

<details>
<summary><strong>How do I uninstall agy-updater?</strong></summary>

From the cloned repository directory:

```bash
sudo make uninstall
```

This removes `/usr/local/bin/agy-updater` and `/usr/local/share/agy-updater` without deleting your installed Antigravity apps in `/opt`.

</details>

---

## 📂 Project Structure

<details>
<summary>View repository layout</summary>

```text
agy-updater/
├── assets/
│   ├── desktop/                # FreeDesktop .desktop specifications
│   │   ├── antigravity-ide.desktop
│   │   └── antigravity.desktop
│   ├── icons/                  # Application icons and branding
│   │   ├── antigravity-ide.png
│   │   ├── antigravity.png
│   │   └── antigravity_logo.png
│   └── demo.gif                # Terminal demonstration GIF
├── bin/
│   └── agy-updater             # CLI entrypoint wrapper (handles auto-sudo)
├── scripts/
│   ├── extract_logo.py         # Extracts PNG icon from installed SVG
│   ├── generate_demo_gif.py    # Generates demo.gif
│   └── install_shortcuts.sh    # Standalone shortcut & icon installer
├── .github/workflows/
│   └── ci.yml                  # CI validation workflow
├── Makefile                    # Standard install / uninstall / check / validate
├── install.sh                  # One-step curl/local installer
├── update.py                   # Core updater & desktop integrator (stdlib only)
├── update.sh                   # Legacy bash compatibility wrapper
├── CONTRIBUTING.md             # Contribution & validation guide
└── LICENSE                     # MIT License
```

</details>

---

## 🤝 Contributing

Contributions, bug reports, and feature suggestions are welcome! See [CONTRIBUTING.md](CONTRIBUTING.md) for development guidelines and how to run `make validate` locally.

## 📄 License

Licensed under the [MIT License](LICENSE).

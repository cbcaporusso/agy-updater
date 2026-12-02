#!/usr/bin/env python3
import os
import sys
import re
import json
import struct
import shutil
import tempfile
import urllib.request
import urllib.parse
import subprocess
import argparse

# Target directories
IDE_DIR = "/opt/antigravity-ide"
X86_DIR = "/opt/Antigravity-x64"

__version__ = "1.0.0"

# Update URL configurations
IDE_UPDATE_URL = "https://antigravity-ide-auto-updater-974169037036.us-central1.run.app/api/update/linux-x64/stable/latest"
X86_MANIFEST_URL = "https://antigravity-hub-auto-updater-974169037036.us-central1.run.app/manifest/latest-x64-linux.yml"

# Network timeouts (seconds)
FETCH_TIMEOUT = 15
DOWNLOAD_TIMEOUT = 60

def find_asset(filename, category, script_dir):
    """Locates an asset file across common repository and system paths"""
    candidates = [
        os.path.join(script_dir, "assets", category, filename),
        os.path.join(script_dir, "assets", filename),
        os.path.join("/usr/local/share/agy-updater/assets", category, filename),
        os.path.join("/usr/local/share/agy-updater/assets", filename),
        os.path.join("/usr/share/agy-updater/assets", category, filename),
        os.path.join("/usr/share/agy-updater/assets", filename),
        os.path.join(script_dir, filename),
    ]
    for p in candidates:
        if os.path.exists(p):
            return p
    return None

# Colors for terminal styling
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

def print_status(msg, status_type="info"):
    if status_type == "success":
        print(f"{Colors.GREEN}[✓] {msg}{Colors.ENDC}")
    elif status_type == "warning":
        print(f"{Colors.WARNING}[!] {msg}{Colors.ENDC}")
    elif status_type == "error":
        print(f"{Colors.FAIL}[✗] {msg}{Colors.ENDC}", file=sys.stderr)
    elif status_type == "info":
        print(f"{Colors.BLUE}[*] {msg}{Colors.ENDC}")
    else:
        print(msg)

def fetch_url(url, timeout=FETCH_TIMEOUT):
    if ' ' in url:
        url = url.replace(' ', '%20')
    req = urllib.request.Request(
        url, 
        headers={'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'}
    )
    with urllib.request.urlopen(req, timeout=timeout) as response:
        return response.read()

def download_file(url, dest_path, timeout=DOWNLOAD_TIMEOUT):
    print_status(f"Downloading {url}...")
    if ' ' in url:
        url = url.replace(' ', '%20')
    req = urllib.request.Request(
        url, 
        headers={'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'}
    )
    with urllib.request.urlopen(req, timeout=timeout) as response:
        total_size = int(response.info().get('Content-Length', 0))
        block_size = 1024 * 1024 # 1MB
        downloaded = 0
        with open(dest_path, 'wb') as f:
            while True:
                block = response.read(block_size)
                if not block:
                    break
                f.write(block)
                downloaded += len(block)
                if total_size > 0:
                    percent = min(100, int(downloaded * 100 / total_size))
                    sys.stdout.write(f"\rProgress: {percent}% ({downloaded // 1024 // 1024}MB / {total_size // 1024 // 1024}MB)")
                    sys.stdout.flush()
    print("\nDownload finished.")

def get_installed_ide_version():
    product_json_path = os.path.join(IDE_DIR, "resources", "app", "product.json")
    if not os.path.exists(product_json_path):
        return None
    try:
        with open(product_json_path, 'r') as f:
            data = json.load(f)
            return data.get("ideVersion") or data.get("version")
    except Exception as e:
        print_status(f"Error reading installed IDE version: {e}", "warning")
        return None

def get_installed_x86_version():
    asar_path = os.path.join(X86_DIR, "resources", "app.asar")
    if not os.path.exists(asar_path):
        return None
    try:
        with open(asar_path, "rb") as f:
            header = f.read(16)
            if len(header) < 16:
                return None
            u0, u1, u2, u3 = struct.unpack("<IIII", header)
            header_json = f.read(u3).decode('utf-8')
            header_data = json.loads(header_json)
            pkg_info = header_data['files']['package.json']
            data_offset = 8 + u1 + int(pkg_info['offset'])
            f.seek(data_offset)
            pkg_json = f.read(pkg_info['size']).decode('utf-8')
            pkg = json.loads(pkg_json)
            return pkg.get('version')
    except Exception as e:
        print_status(f"Error reading installed x86 version from ASAR: {e}", "warning")
        return None

def parse_version(version_str):
    if not version_str:
        return (0,)
    try:
        parts = re.split(r'[^0-9]+', str(version_str))
        return tuple(int(x) for x in parts if x.isdigit())
    except:
        return (0,)

def check_ide_update():
    print_status("Checking for Antigravity IDE updates...")
    try:
        response_bytes = fetch_url(IDE_UPDATE_URL)
        if not response_bytes:
            return None
        data = json.loads(response_bytes.decode('utf-8'))
        url = data.get("url")
        if not url:
            return None
        
        # Extract version segment from url path, e.g. /stable/2.5.4-6665745933926400/
        match = re.search(r'/stable/([^/]+)/', url)
        if match:
            version_full = match.group(1)
        else:
            version_full = data.get("version") or data.get("name") or "latest"
        
        return {
            "version": version_full,
            "version_full": version_full,
            "url": url,
            "name": "Antigravity IDE"
        }
    except Exception as e:
        print_status(f"Failed to check Antigravity IDE update: {e}", "error")
        return None

def check_x86_update():
    print_status("Checking for Antigravity x86 updates...")
    try:
        response_bytes = fetch_url(X86_MANIFEST_URL)
        yaml_str = response_bytes.decode('utf-8')
        
        version_match = re.search(r'^version:\s*[\'"]?([0-9a-zA-Z.-]+)[\'"]?', yaml_str, re.MULTILINE)
        if not version_match:
            print_status("Version not found in manifest", "warning")
            return None
        version = version_match.group(1)
        
        url_match = re.search(r'url:\s*[\'"]?(https://[^\s\'"]+Antigravity\.AppImage)[\'"]?', yaml_str)
        if not url_match:
            print_status("AppImage URL not found in manifest", "warning")
            return None
        appimage_url = url_match.group(1)
            
        # Construct tarball URL by replacing file name
        base_url = appimage_url.rsplit('/', 1)[0]
        tarball_url = f"{base_url}/Antigravity.tar.gz"
        
        return {
            "version": version,
            "url": tarball_url,
            "name": "Antigravity x86"
        }
    except Exception as e:
        print_status(f"Failed to check Antigravity x86 update: {e}", "error")
        return None

def install_app(download_url, target_dir, binary_name, override_version=None):
    """Downloads, extracts and atomically installs a tarball to the target folder"""
    temp_dir = tempfile.mkdtemp(prefix="agy_update_")
    tarball_path = os.path.join(temp_dir, "app.tar.gz")
    extract_dir = os.path.join(temp_dir, "extracted")
    os.makedirs(extract_dir, exist_ok=True)
    staging_dir = None
    backup_dir = None
    
    try:
        # 1. Download
        download_file(download_url, tarball_path)
        
        # 2. Extract
        print_status(f"Extracting files...")
        subprocess.run(["tar", "-xzf", tarball_path, "-C", extract_dir], check=True)
        
        # 3. Find the folder containing binary_name or app structure
        app_source_dir = None
        for root, dirs, files in os.walk(extract_dir):
            if binary_name in files or "chrome-sandbox" in files or "resources" in dirs:
                app_source_dir = root
                break
                
        if not app_source_dir:
            entries = [os.path.join(extract_dir, e) for e in os.listdir(extract_dir)]
            dirs = [e for e in entries if os.path.isdir(e)]
            if len(dirs) == 1:
                app_source_dir = dirs[0]
            else:
                app_source_dir = extract_dir
            
        # 4. Stage new installation on the same filesystem as target_dir
        print_status(f"Installing to {target_dir}...")
        target_abs = os.path.abspath(target_dir)
        parent_dir = os.path.dirname(target_abs)
        target_name = os.path.basename(target_abs)
        os.makedirs(parent_dir, exist_ok=True)

        staging_dir = tempfile.mkdtemp(prefix=f".{target_name}.new.", dir=parent_dir)
        os.chmod(staging_dir, 0o755)
        
        for item in os.listdir(app_source_dir):
            s = os.path.join(app_source_dir, item)
            d = os.path.join(staging_dir, item)
            if os.path.islink(s):
                os.symlink(os.readlink(s), d)
            elif os.path.isdir(s):
                shutil.copytree(s, d, symlinks=True)
            else:
                shutil.copy2(s, d)
                
        # 5. Fix permissions for executable and chrome-sandbox before swapping
        bin_path = os.path.join(staging_dir, binary_name)
        if os.path.exists(bin_path):
            os.chmod(bin_path, 0o755)
            
        sandbox_path = os.path.join(staging_dir, "chrome-sandbox")
        if os.path.exists(sandbox_path):
            try:
                os.chown(sandbox_path, 0, 0)
                os.chmod(sandbox_path, 0o4755)
                print_status("Set correct setuid permissions for chrome-sandbox", "success")
            except Exception as e:
                print_status(f"Failed to set chrome-sandbox permissions (requires root): {e}", "warning")
                
        # Override version in product.json if specified
        if override_version and binary_name in ["antigravity-ide", "antigravity"]:
            product_json_path = os.path.join(staging_dir, "resources", "app", "product.json")
            if os.path.exists(product_json_path):
                try:
                    with open(product_json_path, 'r') as f:
                        data = json.load(f)
                    data["ideVersion"] = override_version
                    with open(product_json_path, 'w') as f:
                        json.dump(data, f, indent=4)
                    print_status(f"Overrode ideVersion in product.json to {override_version} to match release version", "success")
                except Exception as e:
                    print_status(f"Failed to override ideVersion in product.json: {e}", "warning")

        # 6. Atomically swap staged directory into target_dir with rollback on failure
        had_existing = os.path.exists(target_abs)
        if had_existing:
            backup_dir = os.path.join(parent_dir, f".{target_name}.bak.{os.getpid()}")
            if os.path.exists(backup_dir):
                shutil.rmtree(backup_dir)
            os.rename(target_abs, backup_dir)

        try:
            os.rename(staging_dir, target_abs)
            staging_dir = None
        except Exception:
            if backup_dir and os.path.exists(backup_dir) and not os.path.exists(target_abs):
                os.rename(backup_dir, target_abs)
                backup_dir = None
                print_status(f"Rolled back previous installation at {target_dir}", "warning")
            raise

        if backup_dir and os.path.exists(backup_dir):
            shutil.rmtree(backup_dir, ignore_errors=True)
            backup_dir = None

        print_status(f"Successfully installed {binary_name} to {target_dir}", "success")
        return True
        
    except Exception as e:
        print_status(f"Installation failed: {e}", "error")
        return False
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)
        if staging_dir and os.path.exists(staging_dir):
            shutil.rmtree(staging_dir, ignore_errors=True)

def install_shortcuts(script_dir):
    print_status("Installing system-wide shortcuts and icons...")
    
    # Target folders
    apps_dir = "/usr/share/applications"
    pixmaps_dir = "/usr/share/pixmaps"
    bin_dir = "/usr/local/bin"
    
    os.makedirs(apps_dir, exist_ok=True)
    os.makedirs(pixmaps_dir, exist_ok=True)
    os.makedirs(bin_dir, exist_ok=True)
    
    # Files located dynamically
    desktop_ide = find_asset("antigravity-ide.desktop", "desktop", script_dir)
    desktop_x86 = find_asset("antigravity-x86.desktop", "desktop", script_dir)
    desktop_app = find_asset("antigravity.desktop", "desktop", script_dir)
    icon_ide = find_asset("antigravity-ide.png", "icons", script_dir)
    icon_x86 = find_asset("antigravity-x86.png", "icons", script_dir)
    icon_app = find_asset("antigravity.png", "icons", script_dir)
    
    # Copy desktop files
    if desktop_ide and os.path.exists(desktop_ide):
        shutil.copy2(desktop_ide, os.path.join(apps_dir, "antigravity-ide.desktop"))
        print_status(f"Copied antigravity-ide.desktop to {apps_dir}", "success")
    if desktop_x86 and os.path.exists(desktop_x86):
        shutil.copy2(desktop_x86, os.path.join(apps_dir, "antigravity-x86.desktop"))
        print_status(f"Copied antigravity-x86.desktop to {apps_dir}", "success")
    if desktop_app and os.path.exists(desktop_app):
        shutil.copy2(desktop_app, os.path.join(apps_dir, "antigravity.desktop"))
        print_status(f"Copied antigravity.desktop to {apps_dir}", "success")
        
    # Copy icons
    if icon_ide and os.path.exists(icon_ide):
        shutil.copy2(icon_ide, os.path.join(pixmaps_dir, "antigravity-ide.png"))
        print_status(f"Copied antigravity-ide.png to {pixmaps_dir}", "success")
    if icon_x86 and os.path.exists(icon_x86):
        shutil.copy2(icon_x86, os.path.join(pixmaps_dir, "antigravity-x86.png"))
        print_status(f"Copied antigravity-x86.png to {pixmaps_dir}", "success")
    if icon_app and os.path.exists(icon_app):
        shutil.copy2(icon_app, os.path.join(pixmaps_dir, "antigravity.png"))
        print_status(f"Copied antigravity.png to {pixmaps_dir}", "success")
        
    # Create symlinks
    ide_target = os.path.join(IDE_DIR, "bin", "antigravity-ide")
    ide_link = os.path.join(bin_dir, "antigravity-ide")
    if os.path.exists(ide_target):
        if os.path.exists(ide_link) or os.path.islink(ide_link):
            os.remove(ide_link)
        os.symlink(ide_target, ide_link)
        print_status(f"Created symlink {ide_link} -> {ide_target}", "success")
        
    x86_launcher = os.path.join(X86_DIR, "antigravity-launcher")
    x86_bin = os.path.join(X86_DIR, "antigravity")
    if os.path.exists(x86_bin):
        try:
            launcher_content = (
                "#!/usr/bin/env sh\n"
                "export LIBVA_DRIVER_NAME=none\n\n"
                "if [ -t 1 ]; then\n"
                "    # Run in background and detach so terminal remains usable\n"
                f"    \"{x86_bin}\" \"$@\" >/dev/null 2>&1 &\n"
                "else\n"
                "    # Run in foreground (e.g. from desktop entry)\n"
                f"    exec \"{x86_bin}\" \"$@\"\n"
                "fi\n"
            )
            with open(x86_launcher, 'w') as f:
                f.write(launcher_content)
            os.chmod(x86_launcher, 0o755)
            print_status("Created launcher wrapper for Antigravity x86", "success")
        except Exception as e:
            print_status(f"Warning: Could not create x86 launcher: {e}", "warning")
            
    x86_target = x86_launcher
    x86_link = os.path.join(bin_dir, "antigravity-x86")
    x86_link_alt = os.path.join(bin_dir, "antigravity")
    if os.path.exists(x86_target):
        for link in [x86_link, x86_link_alt]:
            if os.path.exists(link) or os.path.islink(link):
                os.remove(link)
            os.symlink(x86_target, link)
            print_status(f"Created symlink {link} -> {x86_target}", "success")
            
    # Patch the launcher script to fix GPU / VA-API crash on exit with Nvidia drivers
    if os.path.exists(ide_target):
        try:
            with open(ide_target, 'r') as f:
                content = f.read()
            modified = False
            if 'export LIBVA_DRIVER_NAME=none' not in content:
                lines = content.splitlines(keepends=True)
                if lines and lines[0].startswith('#!'):
                    if not lines[0].endswith('\n'):
                        lines[0] += '\n'
                    lines.insert(1, 'export LIBVA_DRIVER_NAME=none\n')
                else:
                    lines.insert(0, 'export LIBVA_DRIVER_NAME=none\n')
                content = ''.join(lines)
                modified = True
            if 'ELECTRON_RUN_AS_NODE=1 "$ELECTRON" "$CLI" --disable-features=VaapiVideoDecoder' in content:
                content = content.replace(
                    'ELECTRON_RUN_AS_NODE=1 "$ELECTRON" "$CLI" --disable-features=VaapiVideoDecoder "$@"',
                    'ELECTRON_RUN_AS_NODE=1 "$ELECTRON" "$CLI" "$@"'
                )
                modified = True
            if modified:
                with open(ide_target, 'w') as f:
                    f.write(content)
                print_status("Patched Antigravity IDE launcher script for GPU/Nvidia stability", "success")
        except Exception as e:
            print_status(f"Warning: Could not patch launcher script: {e}", "warning")
            
    # Refresh desktop database
    try:
        if os.path.exists(os.path.join(apps_dir, "antigravity-ide.desktop")):
            subprocess.run(["desktop-file-validate", os.path.join(apps_dir, "antigravity-ide.desktop")], check=False)
        if os.path.exists(os.path.join(apps_dir, "antigravity-x86.desktop")):
            subprocess.run(["desktop-file-validate", os.path.join(apps_dir, "antigravity-x86.desktop")], check=False)
        if os.path.exists(os.path.join(apps_dir, "antigravity.desktop")):
            subprocess.run(["desktop-file-validate", os.path.join(apps_dir, "antigravity.desktop")], check=False)
        subprocess.run(["update-desktop-database", apps_dir], check=False)
        os.utime(apps_dir, None)
        os.utime(pixmaps_dir, None)
        print_status("Refreshed desktop database and icon caches", "success")
    except Exception as e:
        print_status(f"Note: Could not run database validation/refresh commands: {e}", "info")

def print_banner():
    banner = (
        f"{Colors.BOLD}{Colors.BLUE}"
        f"┌─────────────────────────────────────────────────────────────┐\n"
        f"│   agy-updater v{__version__:<5} - Google Antigravity Linux Manager   │\n"
        f"└─────────────────────────────────────────────────────────────┘"
        f"{Colors.ENDC}"
    )
    print(banner)

def main():
    parser = argparse.ArgumentParser(
        prog="agy-updater",
        description="Google Antigravity application manager for Linux (IDE & x86 App)"
    )
    parser.add_argument("-v", "--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument("-c", "--check", action="store_true", help="Check for updates without installing")
    parser.add_argument("-y", "--yes", action="store_true", help="Answer yes to all prompts")
    parser.add_argument("--ide-only", action="store_true", help="Only process Antigravity IDE")
    parser.add_argument("--x86-only", action="store_true", help="Only process Antigravity x86 App")
    parser.add_argument("--force", action="store_true", help="Force update even if already up to date")
    parser.add_argument("--shortcuts-only", action="store_true", help="Only install desktop files and icons")
    parser.add_argument("--no-banner", action="store_true", help="Suppress the startup banner")
    
    args = parser.parse_args()
    
    if not args.no_banner:
        print_banner()
    
    # Ensure run as root for installations/shortcuts
    if not args.check and os.geteuid() != 0:
        print_status("Installation and shortcut setup requires root privileges. Re-run this script with sudo.", "error")
        sys.exit(1)
        
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    if args.shortcuts_only:
        install_shortcuts(script_dir)
        sys.exit(0)
        
    process_ide = not args.x86_only
    process_x86 = not args.ide_only
    
    updates_available = []
    check_errors = []
    
    # 1. Check IDE
    ide_update = None
    installed_ide = None
    if process_ide:
        installed_ide = get_installed_ide_version()
        ide_update = check_ide_update()
        if ide_update:
            local_ver = parse_version(installed_ide)
            remote_ver = parse_version(ide_update["version"])
            needs_update = (remote_ver > local_ver) or (installed_ide is None) or args.force
            
            if needs_update:
                ide_update["needs_update"] = True
                updates_available.append(ide_update)
                print_status(f"Antigravity IDE: {installed_ide or 'Not Installed'} -> {ide_update['version']} {Colors.BOLD}(Update Available){Colors.ENDC}", "warning")
            else:
                print_status(f"Antigravity IDE: {installed_ide} (Up to Date)", "success")
        else:
            check_errors.append("Antigravity IDE")
                
    # 2. Check x86
    x86_update = None
    installed_x86 = None
    if process_x86:
        installed_x86 = get_installed_x86_version()
        x86_update = check_x86_update()
        if x86_update:
            local_ver = parse_version(installed_x86)
            remote_ver = parse_version(x86_update["version"])
            needs_update = (remote_ver > local_ver) or (installed_x86 is None) or args.force
            
            if needs_update:
                x86_update["needs_update"] = True
                updates_available.append(x86_update)
                print_status(f"Antigravity x86: {installed_x86 or 'Not Installed'} -> {x86_update['version']} {Colors.BOLD}(Update Available){Colors.ENDC}", "warning")
            else:
                print_status(f"Antigravity x86: {installed_x86} (Up to Date)", "success")
        else:
            check_errors.append("Antigravity x86")
                
    if args.check:
        if check_errors:
            print_status(f"Update check failed for: {', '.join(check_errors)}", "error")
            sys.exit(1)
        print_status("Check complete. Run without --check and with sudo to install updates.", "info")
        sys.exit(0)
        
    if not updates_available:
        if check_errors:
            print_status(f"Update check failed for: {', '.join(check_errors)}", "error")
            sys.exit(1)
        print_status("Everything is up to date!", "success")
        sys.exit(0)
        
    # Ask for confirmation
    if not args.yes:
        try:
            choice = input(f"\nWould you like to install the available updates? [y/N]: ").strip().lower()
            if choice not in ['y', 'yes']:
                print_status("Update cancelled by user.", "info")
                sys.exit(0)
        except KeyboardInterrupt:
            print()
            sys.exit(1)
            
    # Perform installations
    installed_count = 0
    failed_installs = []
    
    for update in updates_available:
        name = update["name"]
        url = update["url"]
        
        if name == "Antigravity IDE":
            success = install_app(url, IDE_DIR, "antigravity-ide", override_version=update["version"])
            if success:
                installed_count += 1
                print_status(f"Updated Antigravity IDE to {update['version']}", "success")
            else:
                failed_installs.append(name)
        elif name == "Antigravity x86":
            success = install_app(url, X86_DIR, "antigravity")
            if success:
                installed_count += 1
                print_status(f"Updated Antigravity x86 to {update['version']}", "success")
            else:
                failed_installs.append(name)
                    
    if installed_count > 0:
        # Refresh shortcuts, icons, and symbolic links to keep everything in sync
        install_shortcuts(script_dir)

    if failed_installs or check_errors:
        errors = []
        if check_errors:
            errors.append(f"check failed for {', '.join(check_errors)}")
        if failed_installs:
            errors.append(f"install failed for {', '.join(failed_installs)}")
        print_status(f"Update finished with errors ({'; '.join(errors)}).", "error")
        sys.exit(1)

    print_status("Update process finished successfully!", "success")

if __name__ == "__main__":
    main()

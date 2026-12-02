# Contributing to agy-updater

Thank you for helping improve `agy-updater`! Bug reports, feature requests, and pull requests are all welcome.

## Reporting Issues

When opening an issue, please include:

- **Linux distribution & desktop environment** (e.g., Ubuntu 24.04 / GNOME, Fedora 41 / KDE Plasma)
- **Command run and full output** (including any error messages)
- **GPU & driver setup** if the issue involves crashes or rendering

## Development Guidelines

- **Keep `update.py` dependency-free:** Use only the Python 3.6+ standard library so users never need `pip` or virtual environments.
- **Stay POSIX/Bash-safe:** Ensure shell scripts pass `bash -n` and handle paths with spaces safely.
- **Follow FreeDesktop specs:** Any changes to `assets/desktop/*.desktop` must pass `desktop-file-validate`.

## Submitting a Pull Request

1. Fork the repository and create a feature branch from `main`.
2. Make your changes with clear, focused commits.
3. Run the local validation suite before pushing:

   ```bash
   make validate
   ```

4. Open a pull request describing *what* changed and *why*.

## Local Validation & CI

`make validate` mirrors the checks run in [`.github/workflows/ci.yml`](.github/workflows/ci.yml):

| Check | Command |
| :--- | :--- |
| Python syntax | `python3 -m py_compile update.py scripts/extract_logo.py` |
| Shell syntax | `bash -n update.sh bin/agy-updater scripts/install_shortcuts.sh` |
| Desktop entries | `desktop-file-validate assets/desktop/*.desktop` |

CI also verifies `install.sh` syntax and smoke-tests `./bin/agy-updater --version` and `./bin/agy-updater --help`.

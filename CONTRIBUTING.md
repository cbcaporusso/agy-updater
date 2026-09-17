# Contributing to agy-updater

Thank you for your interest in improving `agy-updater`! Contributions, bug reports, and suggestions are welcome.

## How to Contribute

1. **Report Bugs / Feature Requests**: Open an issue on GitHub describing what happened or what you would like to see improved. Include your Linux distribution and desktop environment if relevant.
2. **Submit Pull Requests**:
   - Fork the repository and create your branch from `main`.
   - Ensure your code follows clean formatting and standard conventions.
   - Run `make validate` locally to confirm all Python and shell scripts pass syntax checks and `.desktop` files conform to FreeDesktop specifications.
   - Open a pull request with a descriptive title and summary of changes.

## Local Validation

Before submitting a pull request, run:

```bash
make validate
```

This runs:
- `python3 -m py_compile` on all Python scripts.
- `bash -n` on all shell scripts.
- `desktop-file-validate` on all `.desktop` files in `assets/desktop/`.

Thank you for helping keep Google Antigravity running smoothly on Linux!

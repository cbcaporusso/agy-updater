PREFIX ?= /usr/local
BINDIR ?= $(PREFIX)/bin
DATADIR ?= $(PREFIX)/share/agy-updater

.PHONY: all check test validate install uninstall help

all: help

help:
	@echo "Google Antigravity Updater (agy-updater)"
	@echo ""
	@echo "Available targets:"
	@echo "  install     Install agy-updater and its assets to $(PREFIX)"
	@echo "  uninstall   Remove agy-updater from $(PREFIX)"
	@echo "  check       Check for available updates"
	@echo "  validate    Validate Python code and desktop entries"
	@echo ""

check:
	./bin/agy-updater --check

validate:
	python3 -m py_compile update.py scripts/extract_logo.py
	bash -n update.sh bin/agy-updater install.sh scripts/install_shortcuts.sh
	@if command -v desktop-file-validate >/dev/null 2>&1; then \
		echo "Validating desktop files..."; \
		desktop-file-validate assets/desktop/*.desktop; \
		echo "Desktop files OK"; \
	fi
	@echo "Validation passed successfully!"

install:
	@if [ "$$(id -u)" -ne 0 ]; then \
		echo "Error: 'make install' must be run with sudo or as root." >&2; \
		exit 1; \
	fi
	install -d $(DESTDIR)$(BINDIR)
	install -d $(DESTDIR)$(DATADIR)
	install -d $(DESTDIR)$(DATADIR)/assets/desktop
	install -d $(DESTDIR)$(DATADIR)/assets/icons
	install -d $(DESTDIR)$(DATADIR)/scripts
	install -m 755 update.py $(DESTDIR)$(DATADIR)/update.py
	install -m 755 bin/agy-updater $(DESTDIR)$(BINDIR)/agy-updater
	install -m 755 scripts/install_shortcuts.sh $(DESTDIR)$(DATADIR)/scripts/install_shortcuts.sh
	install -m 755 scripts/extract_logo.py $(DESTDIR)$(DATADIR)/scripts/extract_logo.py
	install -m 644 assets/desktop/*.desktop $(DESTDIR)$(DATADIR)/assets/desktop/
	install -m 644 assets/icons/*.png $(DESTDIR)$(DATADIR)/assets/icons/
	@echo "agy-updater installed successfully to $(BINDIR)/agy-updater"
	@echo "Run 'agy-updater --help' or 'agy-updater --check' to get started."

uninstall:
	@if [ "$$(id -u)" -ne 0 ]; then \
		echo "Error: 'make uninstall' must be run with sudo or as root." >&2; \
		exit 1; \
	fi
	rm -f $(DESTDIR)$(BINDIR)/agy-updater
	rm -rf $(DESTDIR)$(DATADIR)
	@echo "agy-updater uninstalled successfully."

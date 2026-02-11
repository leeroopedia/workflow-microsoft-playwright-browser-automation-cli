# Playwright Browser Automation CLI

> Perform one-off browser automation tasks (screenshots, PDFs, interactive browsing) using Playwright's browser engines from the command line.

## Overview

### What is this?

A Python CLI tool that wraps [Playwright](https://playwright.dev/) to provide simple commands for common browser automation tasks. Instead of writing test scripts, you can capture screenshots, generate PDFs, and open interactive browser sessions directly from your terminal.

### Why use this?

When you need a quick screenshot of a web page, a PDF export, or want to test how a site looks on a specific device, writing a full Playwright script is overkill. This CLI provides ready-made commands for these tasks, with support for device emulation, authentication state persistence, and custom browser contexts. It is based on Playwright's own CLI architecture ([`program.ts`](https://github.com/microsoft/playwright/blob/main/packages/playwright-core/src/cli/program.ts)) repackaged as an extensible Python tool.

### When to use this?

Use this when you need to:
- Capture screenshots of URLs for visual verification, monitoring, or documentation
- Generate PDFs of web pages (using Chromium)
- Test how a page renders with specific viewport sizes, devices, or locales
- Persist login sessions and reuse them across multiple automation runs
- Batch-process multiple URLs for screenshots

**Example use cases:**
- Capture a screenshot of a staging deployment before release
- Generate a PDF report from a dashboard URL
- Test mobile layout by emulating an iPhone viewport
- Save authentication cookies after a manual login, then reuse them in automated captures

---

## Quick Start

### Prerequisites

- Python 3.10+
- Node.js (required by Playwright for browser binaries)

### Installation

```bash
git clone https://github.com/leeroopedia/workflow-microsoft-playwright-browser-automation-cli.git
cd workflow-microsoft-playwright-browser-automation-cli
pip install -r requirements.txt
```

### Install Browser Binaries

```bash
python scripts/run.py install
# Or install only a specific browser:
python scripts/run.py install chromium
```

### Basic Usage

```bash
# Take a screenshot
python scripts/run.py screenshot https://example.com screenshot.png

# Generate a PDF (Chromium only)
python scripts/run.py pdf https://example.com page.pdf

# Open an interactive browser session
python scripts/run.py open https://example.com
```

---

## Project Structure

```
workflow-microsoft-playwright-browser-automation-cli/
├── README.md
├── requirements.txt
├── config/
│   └── default.yaml             # Default configuration (browser, viewport, timeouts)
├── src/
│   ├── __init__.py
│   ├── cli/                     # CLI argument parsing and config loading
│   │   ├── __init__.py
│   │   ├── parser.py            # Subcommand definitions (install, open, screenshot, pdf, storage)
│   │   └── config_loader.py     # YAML config file loading and merging
│   ├── browser/                 # Browser installation and context setup
│   │   ├── __init__.py
│   │   ├── installer.py         # Browser binary installation (wraps playwright install)
│   │   └── context.py           # Browser launch and context configuration
│   ├── capture/                 # Page capture operations
│   │   ├── __init__.py
│   │   ├── screenshot.py        # Screenshot capture (PNG/JPEG, full-page)
│   │   ├── pdf.py               # PDF generation (Chromium, paper formats)
│   │   └── interactive.py       # Interactive browsing session
│   └── storage/                 # Authentication state management
│       ├── __init__.py
│       └── auth_state.py        # Save/load browser storage state (cookies, localStorage)
├── scripts/
│   ├── run.py                   # Main CLI entry point
│   └── batch_screenshots.py     # Batch screenshot utility
├── tests/
│   ├── test_cli_parser.py       # CLI argument parsing tests
│   ├── test_context_config.py   # Context configuration tests
│   └── test_storage.py          # Storage state tests
├── examples/
│   └── urls.txt                 # Example URL list for batch capture
└── .gitignore
```

**Why this structure?** The workflow has four distinct steps (install, configure, capture, manage auth state), each mapped to a dedicated module under `src/`. The `scripts/` directory provides clear entry points, while `config/` externalizes defaults that users can customize without modifying code.

---

## Configuration

### Config File

The default configuration lives in `config/default.yaml`. You can override it with `--config`:

```bash
python scripts/run.py --config my_config.yaml screenshot https://example.com out.png
```

### Key Parameters

| Parameter | CLI Flag | Default | Description |
|-----------|----------|---------|-------------|
| Browser | `-b`, `--browser` | `chromium` | Browser engine: chromium, firefox, webkit (or aliases cr, ff, wk) |
| Device | `--device` | None | Device emulation (e.g., `"iPhone 13 Pro"`) |
| Viewport | `--viewport-size` | `1280,720` | Viewport dimensions as `width,height` |
| Color scheme | `--color-scheme` | None | `light` or `dark` |
| Geolocation | `--geolocation` | None | GPS coordinates as `lat,long` |
| Timezone | `--timezone` | None | Timezone ID (e.g., `Europe/Rome`) |
| Locale | `--lang` | None | Language/locale (e.g., `en-GB`) |
| Proxy | `--proxy-server` | None | HTTP/SOCKS proxy URL |
| Timeout | `--timeout` | `30000` | Action timeout in milliseconds |
| Load auth | `--load-storage` | None | JSON file with saved auth state |
| Save auth | `--save-storage` | None | Save auth state to JSON on exit |
| Full page | `--full-page` | `false` | Capture entire scrollable page (screenshot only) |
| Paper format | `--paper-format` | `Letter` | PDF paper size (pdf only) |
| Wait selector | `--wait-for-selector` | None | CSS selector to wait for before capture |
| Wait timeout | `--wait-for-timeout` | None | Milliseconds to wait before capture |

---

## Detailed Usage

### Step 1: Install Browsers

```bash
# Install all default browsers
python scripts/run.py install

# Install specific browsers
python scripts/run.py install chromium firefox

# Install with OS-level dependencies (Linux)
python scripts/run.py install --with-deps

# List installed browsers
python scripts/run.py install --list
```

### Step 2: Capture Screenshots

```bash
# Basic screenshot
python scripts/run.py screenshot https://example.com page.png

# Full-page screenshot in Firefox
python scripts/run.py screenshot https://example.com full.png -b firefox --full-page

# Mobile device emulation
python scripts/run.py screenshot https://example.com mobile.png --device "iPhone 13 Pro"

# Dark mode, custom viewport
python scripts/run.py screenshot https://example.com dark.png \
    --color-scheme dark --viewport-size 1920,1080

# Wait for a specific element before capturing
python scripts/run.py screenshot https://example.com loaded.png \
    --wait-for-selector ".main-content"
```

### Step 3: Generate PDFs

```bash
# Basic PDF (Chromium only)
python scripts/run.py pdf https://example.com page.pdf

# A4 paper format
python scripts/run.py pdf https://example.com report.pdf --paper-format A4

# Wait for dynamic content
python scripts/run.py pdf https://example.com report.pdf --wait-for-timeout 3000
```

### Step 4: Interactive Browsing

```bash
# Open a URL in Chromium
python scripts/run.py open https://example.com

# Open in WebKit with dark mode
python scripts/run.py open https://example.com -b webkit --color-scheme dark

# Save authentication state after manual login
python scripts/run.py open https://myapp.com --save-storage auth.json

# Reuse saved authentication
python scripts/run.py screenshot https://myapp.com/dashboard dash.png --load-storage auth.json
```

### Step 5: Batch Screenshots

```bash
# Create a file with URLs (one per line)
# Then run the batch script:
python scripts/batch_screenshots.py examples/urls.txt output_dir/

# With options
python scripts/batch_screenshots.py urls.txt output/ -b firefox --full-page
```

---

## Development

### Running Tests

```bash
pip install pytest
pytest tests/ -v
```

### Code Style

The project uses standard Python conventions with type hints throughout. Run a linter with:

```bash
pip install flake8
flake8 src/ scripts/ tests/
```

---

## References

- [Playwright Documentation](https://playwright.dev/)
- [Playwright CLI Reference](https://playwright.dev/docs/cli)
- [Playwright Python API](https://playwright.dev/python/docs/api/class-playwright)
- [Source: program.ts](https://github.com/microsoft/playwright/blob/main/packages/playwright-core/src/cli/program.ts) - Original CLI implementation
- [Source: screenshotter.ts](https://github.com/microsoft/playwright/blob/main/packages/playwright-core/src/server/screenshotter.ts) - Screenshot engine

---

## License

This project is provided under the [MIT License](https://opensource.org/licenses/MIT).

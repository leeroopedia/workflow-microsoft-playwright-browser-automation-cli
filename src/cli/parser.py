"""
CLI argument parsing.

Defines the command-line interface for all browser automation commands:
install, open, screenshot, pdf, and storage management.
"""

import argparse

from src import __version__


def create_parser() -> argparse.ArgumentParser:
    """Create the top-level argument parser with subcommands.

    Returns:
        A configured ArgumentParser instance.
    """
    parser = argparse.ArgumentParser(
        prog="playwright-automation",
        description=(
            "Playwright Browser Automation CLI - Perform one-off browser tasks "
            "(screenshots, PDFs, interactive browsing) without writing test files."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--version", action="version", version=f"%(prog)s {__version__}"
    )
    parser.add_argument(
        "--config", default=None,
        help="Path to YAML config file (default: config/default.yaml)"
    )
    parser.add_argument(
        "--verbose", "-v", action="store_true",
        help="Enable verbose (DEBUG) logging"
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    _add_install_command(subparsers)
    _add_open_command(subparsers)
    _add_screenshot_command(subparsers)
    _add_pdf_command(subparsers)
    _add_storage_command(subparsers)

    return parser


def _add_browser_options(parser: argparse.ArgumentParser) -> None:
    """Add common browser/context options to a subcommand parser."""
    group = parser.add_argument_group("Browser options")
    group.add_argument(
        "-b", "--browser", default="chromium",
        choices=["chromium", "firefox", "webkit", "cr", "ff", "wk"],
        help="Browser engine to use (default: chromium)"
    )
    group.add_argument("--channel", default=None, help="Chromium channel (chrome, msedge, etc.)")
    group.add_argument("--device", default=None, help='Device to emulate (e.g., "iPhone 13 Pro")')
    group.add_argument("--viewport-size", default=None, help='Viewport as "width,height" (e.g., "1280,720")')
    group.add_argument("--color-scheme", default=None, choices=["light", "dark"], help="Preferred color scheme")
    group.add_argument("--geolocation", default=None, help='Geolocation as "lat,long" (e.g., "37.82,-122.48")')
    group.add_argument("--timezone", default=None, help='Timezone ID (e.g., "Europe/Rome")')
    group.add_argument("--lang", default=None, help='Locale (e.g., "en-GB")')
    group.add_argument("--user-agent", default=None, help="Custom user agent string")
    group.add_argument("--proxy-server", default=None, help="Proxy server URL")
    group.add_argument("--proxy-bypass", default=None, help="Comma-separated domains to bypass proxy")
    group.add_argument("--ignore-https-errors", action="store_true", help="Ignore HTTPS certificate errors")
    group.add_argument("--timeout", type=int, default=30000, help="Action timeout in ms (default: 30000)")
    group.add_argument("--load-storage", default=None, help="Load auth state from this JSON file")
    group.add_argument("--save-storage", default=None, help="Save auth state to this JSON file on exit")


def _add_install_command(subparsers) -> None:
    """Add the 'install' subcommand."""
    p = subparsers.add_parser(
        "install",
        help="Install browser binaries",
        description="Download and install Playwright browser engines.",
    )
    p.add_argument("browsers", nargs="*", default=None, help="Browsers to install (default: all)")
    p.add_argument("--with-deps", action="store_true", help="Also install OS-level dependencies")
    p.add_argument("--force", action="store_true", help="Force reinstall")
    p.add_argument("--list", action="store_true", dest="list_installed", help="List installed browsers")


def _add_open_command(subparsers) -> None:
    """Add the 'open' subcommand."""
    p = subparsers.add_parser(
        "open",
        help="Open URL in an interactive browser",
        description="Launch a browser window for interactive browsing.",
    )
    p.add_argument("url", nargs="?", default=None, help="URL to open")
    _add_browser_options(p)


def _add_screenshot_command(subparsers) -> None:
    """Add the 'screenshot' subcommand."""
    p = subparsers.add_parser(
        "screenshot",
        help="Capture a page screenshot",
        description="Navigate to a URL and save a screenshot.",
    )
    p.add_argument("url", help="URL to capture")
    p.add_argument("output", help="Output file path (e.g., screenshot.png)")
    p.add_argument("--full-page", action="store_true", help="Capture the full scrollable page")
    p.add_argument("--wait-for-selector", default=None, help="Wait for this CSS selector before capture")
    p.add_argument("--wait-for-timeout", type=int, default=None, help="Wait this many ms before capture")
    p.add_argument("--format", default=None, choices=["png", "jpeg"], help="Image format")
    p.add_argument("--quality", type=int, default=None, help="JPEG quality (0-100)")
    _add_browser_options(p)


def _add_pdf_command(subparsers) -> None:
    """Add the 'pdf' subcommand."""
    p = subparsers.add_parser(
        "pdf",
        help="Save page as PDF (Chromium only)",
        description="Navigate to a URL and save the page as a PDF file.",
    )
    p.add_argument("url", help="URL to render as PDF")
    p.add_argument("output", help="Output PDF file path")
    p.add_argument(
        "--paper-format", default="Letter",
        choices=["Letter", "Legal", "Tabloid", "Ledger", "A0", "A1", "A2", "A3", "A4", "A5", "A6"],
        help="Paper format (default: Letter)"
    )
    p.add_argument("--wait-for-selector", default=None, help="Wait for this CSS selector before capture")
    p.add_argument("--wait-for-timeout", type=int, default=None, help="Wait this many ms before capture")
    _add_browser_options(p)


def _add_storage_command(subparsers) -> None:
    """Add the 'storage' subcommand."""
    p = subparsers.add_parser(
        "storage",
        help="Inspect saved authentication state",
        description="View summary of a saved storage state file.",
    )
    p.add_argument("path", help="Path to the storage state JSON file")

#!/usr/bin/env python3
"""
Playwright Browser Automation CLI - Main entry point.

Perform one-off browser automation tasks (screenshots, PDFs, interactive
browsing) using Playwright's browser engines without writing test files.

Usage:
    python scripts/run.py install [browsers...]
    python scripts/run.py screenshot <url> <output> [options]
    python scripts/run.py pdf <url> <output> [options]
    python scripts/run.py open [url] [options]
    python scripts/run.py storage <path>
    python scripts/run.py --help
"""

import logging
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.cli.parser import create_parser
from src.cli.config_loader import load_config, merge_cli_args
from src.browser.installer import install_browsers, list_installed_browsers
from src.browser.context import ContextConfig, launch_browser_and_context
from src.capture.screenshot import capture_screenshot
from src.capture.pdf import capture_pdf
from src.capture.interactive import open_interactive
from src.storage.auth_state import get_storage_summary, save_storage_state

logger = logging.getLogger("playwright_automation")


def setup_logging(verbose: bool = False) -> None:
    """Configure logging format and level."""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


def _parse_viewport(viewport_str: str):
    """Parse a 'width,height' string into (width, height) integers."""
    try:
        parts = viewport_str.split(",")
        w, h = int(parts[0].strip()), int(parts[1].strip())
        return w, h
    except (ValueError, IndexError):
        raise ValueError(
            f"Invalid viewport format: '{viewport_str}'. Use 'width,height' (e.g., '1280,720')."
        )


def _parse_geolocation(geo_str: str):
    """Parse a 'lat,long' string into (latitude, longitude) floats."""
    try:
        parts = geo_str.split(",")
        lat, lon = float(parts[0].strip()), float(parts[1].strip())
        return lat, lon
    except (ValueError, IndexError):
        raise ValueError(
            f"Invalid geolocation format: '{geo_str}'. Use 'lat,long' (e.g., '37.82,-122.48')."
        )


def _build_context_config(args) -> ContextConfig:
    """Build a ContextConfig from parsed CLI arguments."""
    config = ContextConfig(
        browser=getattr(args, "browser", "chromium"),
        channel=getattr(args, "channel", None),
        timeout=getattr(args, "timeout", 30000),
        ignore_https_errors=getattr(args, "ignore_https_errors", False),
        locale=getattr(args, "lang", None),
        timezone=getattr(args, "timezone", None),
        user_agent=getattr(args, "user_agent", None),
        proxy_server=getattr(args, "proxy_server", None),
        proxy_bypass=getattr(args, "proxy_bypass", None),
        color_scheme=getattr(args, "color_scheme", None),
        device=getattr(args, "device", None),
        storage_state_path=getattr(args, "load_storage", None),
    )

    viewport_str = getattr(args, "viewport_size", None)
    if viewport_str:
        w, h = _parse_viewport(viewport_str)
        config.viewport_width = w
        config.viewport_height = h

    geo_str = getattr(args, "geolocation", None)
    if geo_str:
        config.geolocation = _parse_geolocation(geo_str)

    return config


def cmd_install(args) -> None:
    """Handle the 'install' command."""
    if args.list_installed:
        output = list_installed_browsers()
        print(output)
        return

    browsers = args.browsers if args.browsers else None
    install_browsers(browsers=browsers, with_deps=args.with_deps, force=args.force)


def cmd_screenshot(args) -> None:
    """Handle the 'screenshot' command."""
    config = _build_context_config(args)
    config.headless = True

    from playwright.sync_api import sync_playwright

    with sync_playwright() as pw:
        browser, context = launch_browser_and_context(pw, config)
        try:
            path = capture_screenshot(
                context=context,
                url=args.url,
                output_path=args.output,
                full_page=args.full_page,
                wait_for_selector=args.wait_for_selector,
                wait_for_timeout=args.wait_for_timeout,
                image_format=getattr(args, "format", None),
                quality=args.quality,
            )
            print(f"Screenshot saved: {path}")
        finally:
            browser.close()


def cmd_pdf(args) -> None:
    """Handle the 'pdf' command."""
    browser_name = getattr(args, "browser", "chromium")
    if browser_name not in ("chromium", "cr"):
        logger.error("PDF generation is only supported with Chromium.")
        sys.exit(1)

    config = _build_context_config(args)
    config.browser = "chromium"
    config.headless = True

    from playwright.sync_api import sync_playwright

    with sync_playwright() as pw:
        browser, context = launch_browser_and_context(pw, config)
        try:
            path = capture_pdf(
                context=context,
                url=args.url,
                output_path=args.output,
                paper_format=args.paper_format,
                wait_for_selector=args.wait_for_selector,
                wait_for_timeout=args.wait_for_timeout,
            )
            print(f"PDF saved: {path}")
        finally:
            browser.close()


def cmd_open(args) -> None:
    """Handle the 'open' command."""
    config = _build_context_config(args)
    config.headless = False

    from playwright.sync_api import sync_playwright

    with sync_playwright() as pw:
        browser, context = launch_browser_and_context(pw, config)
        try:
            open_interactive(
                browser=browser,
                context=context,
                url=args.url,
                save_storage_path=getattr(args, "save_storage", None),
            )
        finally:
            try:
                browser.close()
            except Exception:
                pass


def cmd_storage(args) -> None:
    """Handle the 'storage' command."""
    summary = get_storage_summary(args.path)
    if summary:
        print(summary)
    else:
        print(f"Could not read storage state from: {args.path}")
        sys.exit(1)


def main() -> None:
    """Main CLI entry point."""
    parser = create_parser()
    args = parser.parse_args()

    setup_logging(verbose=getattr(args, "verbose", False))

    if not args.command:
        parser.print_help()
        sys.exit(0)

    commands = {
        "install": cmd_install,
        "screenshot": cmd_screenshot,
        "pdf": cmd_pdf,
        "open": cmd_open,
        "storage": cmd_storage,
    }

    handler = commands.get(args.command)
    if not handler:
        parser.print_help()
        sys.exit(1)

    try:
        handler(args)
    except KeyboardInterrupt:
        logger.info("Interrupted.")
        sys.exit(130)
    except Exception as e:
        logger.error("%s: %s", type(e).__name__, e)
        sys.exit(1)


if __name__ == "__main__":
    main()

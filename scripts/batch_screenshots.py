#!/usr/bin/env python3
"""
Batch screenshot capture script.

Reads a list of URLs (one per line) from a text file and captures
a screenshot of each, saving them to an output directory.

Usage:
    python scripts/batch_screenshots.py urls.txt output_dir/
    python scripts/batch_screenshots.py urls.txt output_dir/ --browser firefox --full-page
"""

import argparse
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.browser.context import ContextConfig, launch_browser_and_context
from src.capture.screenshot import capture_screenshot

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("batch_screenshots")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Capture screenshots for a list of URLs."
    )
    parser.add_argument("url_file", help="Text file with one URL per line")
    parser.add_argument("output_dir", help="Directory to save screenshots")
    parser.add_argument("-b", "--browser", default="chromium", help="Browser engine")
    parser.add_argument("--full-page", action="store_true", help="Full page screenshots")
    parser.add_argument("--format", default="png", choices=["png", "jpeg"])
    args = parser.parse_args()

    url_file = Path(args.url_file)
    if not url_file.exists():
        logger.error("URL file not found: %s", url_file)
        sys.exit(1)

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    urls = [
        line.strip()
        for line in url_file.read_text().splitlines()
        if line.strip() and not line.strip().startswith("#")
    ]

    if not urls:
        logger.error("No URLs found in %s", url_file)
        sys.exit(1)

    logger.info("Capturing %d screenshots to %s", len(urls), output_dir)

    config = ContextConfig(browser=args.browser, headless=True)

    from playwright.sync_api import sync_playwright

    with sync_playwright() as pw:
        browser, context = launch_browser_and_context(pw, config)
        try:
            for i, url in enumerate(urls, start=1):
                safe_name = (
                    url.replace("https://", "")
                    .replace("http://", "")
                    .replace("/", "_")
                    .replace(":", "_")[:80]
                )
                filename = f"{i:03d}_{safe_name}.{args.format}"
                output_path = str(output_dir / filename)

                try:
                    capture_screenshot(
                        context=context,
                        url=url,
                        output_path=output_path,
                        full_page=args.full_page,
                        image_format=args.format,
                    )
                    logger.info("[%d/%d] Captured: %s", i, len(urls), url)
                except Exception as e:
                    logger.error("[%d/%d] Failed: %s - %s", i, len(urls), url, e)
        finally:
            browser.close()

    logger.info("Batch capture complete.")


if __name__ == "__main__":
    main()

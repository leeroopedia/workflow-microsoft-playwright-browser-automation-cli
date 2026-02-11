"""
Screenshot capture operations.

Navigates to a URL and captures a screenshot as PNG or JPEG, with support
for full-page capture, wait conditions, and custom viewports.
"""

import logging
from pathlib import Path
from typing import Optional

from playwright.sync_api import BrowserContext, Page

logger = logging.getLogger(__name__)


def _open_page(context: BrowserContext, url: str) -> Page:
    """Open a URL in a new page within the given context.

    Handles local file paths and URLs without protocol prefix.

    Args:
        context: The browser context to use.
        url: URL or file path to navigate to.

    Returns:
        The Page object after navigation.
    """
    page = context.new_page()

    resolved_url = url
    local_path = Path(url)
    if local_path.exists():
        resolved_url = f"file://{local_path.resolve()}"
    elif not url.startswith(("http", "file://", "about:", "data:")):
        resolved_url = f"http://{url}"

    logger.info("Navigating to %s", resolved_url)
    page.goto(resolved_url, wait_until="load")
    return page


def _wait_for_page(
    page: Page,
    wait_for_selector: Optional[str] = None,
    wait_for_timeout: Optional[int] = None,
) -> None:
    """Wait for optional conditions before capture.

    Args:
        page: The page to wait on.
        wait_for_selector: CSS selector to wait for before capture.
        wait_for_timeout: Milliseconds to wait before capture.
    """
    if wait_for_selector:
        logger.info("Waiting for selector: %s", wait_for_selector)
        page.wait_for_selector(wait_for_selector)

    if wait_for_timeout:
        logger.info("Waiting for timeout: %d ms", wait_for_timeout)
        page.wait_for_timeout(wait_for_timeout)


def capture_screenshot(
    context: BrowserContext,
    url: str,
    output_path: str,
    full_page: bool = False,
    wait_for_selector: Optional[str] = None,
    wait_for_timeout: Optional[int] = None,
    image_format: Optional[str] = None,
    quality: Optional[int] = None,
) -> str:
    """Capture a screenshot of a web page.

    Args:
        context: The browser context to use.
        url: URL to navigate to and capture.
        output_path: File path to save the screenshot.
        full_page: If True, capture the full scrollable page.
        wait_for_selector: Optional CSS selector to wait for before capture.
        wait_for_timeout: Optional timeout in ms to wait before capture.
        image_format: Image format ("png" or "jpeg"). Inferred from path if not given.
        quality: JPEG quality (0-100). Only used for JPEG format.

    Returns:
        The absolute path to the saved screenshot.
    """
    page = _open_page(context, url)
    _wait_for_page(page, wait_for_selector, wait_for_timeout)

    screenshot_opts: dict = {
        "path": output_path,
        "full_page": full_page,
    }

    if image_format:
        screenshot_opts["type"] = image_format
    if quality is not None:
        screenshot_opts["quality"] = quality

    logger.info("Capturing screenshot to %s (full_page=%s)", output_path, full_page)
    page.screenshot(**screenshot_opts)
    page.close()

    resolved = str(Path(output_path).resolve())
    logger.info("Screenshot saved: %s", resolved)
    return resolved

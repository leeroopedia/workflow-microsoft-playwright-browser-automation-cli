"""
Interactive browser session.

Opens a browser window for manual interaction, with optional URL navigation
and authentication state management.
"""

import logging
import signal
import sys
from pathlib import Path
from typing import Optional

from playwright.sync_api import Browser, BrowserContext

logger = logging.getLogger(__name__)


def open_interactive(
    browser: Browser,
    context: BrowserContext,
    url: Optional[str] = None,
    save_storage_path: Optional[str] = None,
) -> None:
    """Open an interactive browser session.

    Launches a visible browser window. The user can interact with the page
    manually. When all pages are closed, the browser exits. Optionally saves
    authentication state (cookies, localStorage) on exit.

    Args:
        browser: The launched browser instance.
        context: The browser context to use.
        url: Optional URL to navigate to on startup.
        save_storage_path: If set, save storage state to this path on exit.
    """
    page = context.pages[0] if context.pages else context.new_page()

    if url:
        resolved_url = url
        local_path = Path(url)
        if local_path.exists():
            resolved_url = f"file://{local_path.resolve()}"
        elif not url.startswith(("http", "file://", "about:", "data:")):
            resolved_url = f"http://{url}"

        logger.info("Navigating to %s", resolved_url)
        page.goto(resolved_url)

    logger.info("Interactive session started. Close all browser tabs to exit.")

    def _on_close(page_instance):
        remaining = sum(
            len(ctx.pages) for ctx in browser.contexts
        )
        if remaining == 0:
            logger.info("All pages closed. Ending session.")

    context.on("page", lambda p: p.on("close", lambda: _on_close(p)))

    # Wait until the browser disconnects (user closes all windows)
    try:
        browser.on("disconnected", lambda: None)
        # Block until the browser is closed
        page.wait_for_event("close", timeout=0)

        # Check if more pages remain
        while any(len(ctx.pages) > 0 for ctx in browser.contexts):
            remaining_pages = [
                p for ctx in browser.contexts for p in ctx.pages
            ]
            if remaining_pages:
                remaining_pages[0].wait_for_event("close", timeout=0)

    except KeyboardInterrupt:
        logger.info("Interrupted by user.")
    except Exception:
        pass  # Browser was closed

    # Save storage state if requested
    if save_storage_path:
        try:
            logger.info("Saving storage state to %s", save_storage_path)
            context.storage_state(path=save_storage_path)
            logger.info("Storage state saved.")
        except Exception as e:
            logger.warning("Could not save storage state: %s", e)

    logger.info("Interactive session ended.")

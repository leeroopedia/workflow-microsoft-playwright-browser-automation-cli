"""
PDF generation operations.

Navigates to a URL and saves the page as a PDF file. PDF generation
is only supported with the Chromium browser engine.
"""

import logging
from pathlib import Path
from typing import Optional

from playwright.sync_api import BrowserContext

from .screenshot import _open_page, _wait_for_page

logger = logging.getLogger(__name__)

PAPER_FORMATS = [
    "Letter", "Legal", "Tabloid", "Ledger",
    "A0", "A1", "A2", "A3", "A4", "A5", "A6",
]


def capture_pdf(
    context: BrowserContext,
    url: str,
    output_path: str,
    paper_format: str = "Letter",
    wait_for_selector: Optional[str] = None,
    wait_for_timeout: Optional[int] = None,
) -> str:
    """Generate a PDF from a web page.

    Note: PDF generation only works with the Chromium browser engine.

    Args:
        context: The browser context (must be Chromium-based).
        url: URL to navigate to and render as PDF.
        output_path: File path to save the PDF.
        paper_format: Paper format (Letter, Legal, Tabloid, Ledger, A0-A6).
        wait_for_selector: Optional CSS selector to wait for before capture.
        wait_for_timeout: Optional timeout in ms to wait before capture.

    Returns:
        The absolute path to the saved PDF file.

    Raises:
        ValueError: If the paper format is not supported.
    """
    if paper_format not in PAPER_FORMATS:
        raise ValueError(
            f"Unsupported paper format '{paper_format}'. "
            f"Supported: {', '.join(PAPER_FORMATS)}"
        )

    page = _open_page(context, url)
    _wait_for_page(page, wait_for_selector, wait_for_timeout)

    logger.info("Generating PDF to %s (format=%s)", output_path, paper_format)
    page.pdf(path=output_path, format=paper_format)
    page.close()

    resolved = str(Path(output_path).resolve())
    logger.info("PDF saved: %s", resolved)
    return resolved

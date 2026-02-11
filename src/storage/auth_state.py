"""
Authentication state management.

Provides utilities for saving and loading browser storage state (cookies,
localStorage) to enable authenticated automation across multiple CLI sessions.
"""

import json
import logging
from pathlib import Path
from typing import Any, Dict, Optional

from playwright.sync_api import BrowserContext

logger = logging.getLogger(__name__)


def save_storage_state(
    context: BrowserContext,
    path: str,
) -> str:
    """Save the current browser context's storage state to a JSON file.

    The storage state includes cookies and localStorage for all origins,
    enabling authenticated sessions to be replayed without re-logging in.

    Args:
        context: The browser context whose state to save.
        path: File path to write the storage state JSON.

    Returns:
        The absolute path to the saved storage file.
    """
    output = Path(path).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)

    logger.info("Saving storage state to %s", output)
    context.storage_state(path=str(output))
    logger.info("Storage state saved successfully.")

    return str(output)


def load_storage_state(path: str) -> Dict[str, Any]:
    """Load and validate a previously saved storage state file.

    Args:
        path: Path to the storage state JSON file.

    Returns:
        The parsed storage state dictionary.

    Raises:
        FileNotFoundError: If the storage file does not exist.
        ValueError: If the file is not valid JSON or has unexpected structure.
    """
    file_path = Path(path)
    if not file_path.exists():
        raise FileNotFoundError(f"Storage state file not found: {path}")

    logger.info("Loading storage state from %s", path)
    content = file_path.read_text(encoding="utf-8")

    try:
        state = json.loads(content)
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON in storage state file: {e}") from e

    if not isinstance(state, dict):
        raise ValueError("Storage state must be a JSON object at the top level.")

    cookie_count = len(state.get("cookies", []))
    origin_count = len(state.get("origins", []))
    logger.info(
        "Loaded storage state: %d cookies, %d origins", cookie_count, origin_count
    )

    return state


def get_storage_summary(path: str) -> Optional[str]:
    """Get a human-readable summary of a storage state file.

    Args:
        path: Path to the storage state JSON file.

    Returns:
        A summary string, or None if the file doesn't exist.
    """
    try:
        state = load_storage_state(path)
    except (FileNotFoundError, ValueError):
        return None

    cookies = state.get("cookies", [])
    origins = state.get("origins", [])

    lines = [f"Storage state: {path}"]
    lines.append(f"  Cookies: {len(cookies)}")
    if cookies:
        domains = sorted(set(c.get("domain", "unknown") for c in cookies))
        lines.append(f"  Cookie domains: {', '.join(domains)}")
    lines.append(f"  Origins with localStorage: {len(origins)}")
    if origins:
        origin_urls = sorted(o.get("origin", "unknown") for o in origins)
        lines.append(f"  Origins: {', '.join(origin_urls)}")

    return "\n".join(lines)

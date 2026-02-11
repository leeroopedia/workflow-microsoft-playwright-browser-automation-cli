"""
Browser installation management.

Wraps Playwright's browser installation commands to ensure the required
browser binaries (Chromium, Firefox, WebKit) are available on the system.
"""

import logging
import subprocess
import sys
from typing import List, Optional

logger = logging.getLogger(__name__)

SUPPORTED_BROWSERS = ["chromium", "firefox", "webkit", "chrome", "msedge", "ffmpeg"]


def install_browsers(
    browsers: Optional[List[str]] = None,
    with_deps: bool = False,
    force: bool = False,
) -> None:
    """Install Playwright browser binaries.

    Downloads the specified browser engines (or all defaults if none specified).
    Optionally installs OS-level system dependencies required to run the browsers.

    Args:
        browsers: List of browser names to install (e.g., ["chromium", "firefox"]).
                  If None, installs the default set.
        with_deps: If True, also install OS-level system dependencies.
        force: If True, force reinstall even if already present.

    Raises:
        subprocess.CalledProcessError: If the installation command fails.
        ValueError: If an unsupported browser name is given.
    """
    if browsers:
        for b in browsers:
            if b not in SUPPORTED_BROWSERS:
                raise ValueError(
                    f"Unsupported browser '{b}'. "
                    f"Supported: {', '.join(SUPPORTED_BROWSERS)}"
                )

    cmd = [sys.executable, "-m", "playwright", "install"]

    if browsers:
        cmd.extend(browsers)
    if with_deps:
        cmd.append("--with-deps")
    if force:
        cmd.append("--force")

    logger.info("Installing browsers: %s", " ".join(cmd))
    subprocess.run(cmd, check=True)
    logger.info("Browser installation complete.")


def list_installed_browsers() -> str:
    """List currently installed Playwright browsers.

    Returns:
        Output string from the playwright install --list command.
    """
    cmd = [sys.executable, "-m", "playwright", "install", "--list"]
    result = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return result.stdout


def install_system_deps(browsers: Optional[List[str]] = None) -> None:
    """Install OS-level dependencies needed to run browsers.

    This may require elevated privileges (sudo) on Linux systems.

    Args:
        browsers: Specific browsers to install deps for. None = all defaults.
    """
    cmd = [sys.executable, "-m", "playwright", "install-deps"]
    if browsers:
        cmd.extend(browsers)

    logger.info("Installing system dependencies: %s", " ".join(cmd))
    subprocess.run(cmd, check=True)
    logger.info("System dependency installation complete.")

"""
Browser context configuration and launch.

Handles selecting a browser engine (Chromium, Firefox, WebKit), applying
device emulation, viewport, geolocation, proxy, and other context options,
then launching the browser with a fully configured BrowserContext.
"""

import logging
from dataclasses import dataclass, field
from typing import Any, Dict, Optional, Tuple

from playwright.sync_api import (
    Browser,
    BrowserContext,
    BrowserType,
    Playwright,
)

logger = logging.getLogger(__name__)

BROWSER_ALIASES = {
    "cr": "chromium",
    "ff": "firefox",
    "wk": "webkit",
    "chromium": "chromium",
    "firefox": "firefox",
    "webkit": "webkit",
}


@dataclass
class ContextConfig:
    """Configuration for a browser context.

    Attributes:
        browser: Browser engine name or alias (cr, ff, wk, chromium, firefox, webkit).
        channel: Chromium distribution channel (e.g., "chrome", "msedge").
        headless: Whether to run the browser in headless mode.
        device: Device name for emulation (e.g., "iPhone 13 Pro").
        viewport_width: Viewport width in pixels.
        viewport_height: Viewport height in pixels.
        color_scheme: Preferred color scheme ("light" or "dark").
        geolocation: Tuple of (latitude, longitude).
        locale: Language/locale string (e.g., "en-GB").
        timezone: Timezone ID (e.g., "Europe/Rome").
        user_agent: Custom user agent string.
        proxy_server: Proxy server URL.
        proxy_bypass: Comma-separated domains to bypass proxy.
        ignore_https_errors: Whether to ignore HTTPS certificate errors.
        storage_state_path: Path to a JSON file with saved storage state.
        timeout: Default timeout in milliseconds for actions.
        user_data_dir: Path to a persistent user data directory.
    """

    browser: str = "chromium"
    channel: Optional[str] = None
    headless: bool = True
    device: Optional[str] = None
    viewport_width: Optional[int] = 1280
    viewport_height: Optional[int] = 720
    color_scheme: Optional[str] = None
    geolocation: Optional[Tuple[float, float]] = None
    locale: Optional[str] = None
    timezone: Optional[str] = None
    user_agent: Optional[str] = None
    proxy_server: Optional[str] = None
    proxy_bypass: Optional[str] = None
    ignore_https_errors: bool = False
    storage_state_path: Optional[str] = None
    timeout: int = 30000
    user_data_dir: Optional[str] = None
    extra_launch_options: Dict[str, Any] = field(default_factory=dict)


def resolve_browser_type(pw: Playwright, name: str) -> BrowserType:
    """Resolve a browser name/alias to a Playwright BrowserType.

    Args:
        pw: The Playwright instance.
        name: Browser name or alias (e.g., "cr", "chromium", "ff", "webkit").

    Returns:
        The corresponding BrowserType object.

    Raises:
        ValueError: If the browser name is not recognized.
    """
    canonical = BROWSER_ALIASES.get(name.lower())
    if not canonical:
        raise ValueError(
            f"Unknown browser '{name}'. "
            f"Supported: {', '.join(sorted(BROWSER_ALIASES.keys()))}"
        )

    browser_map = {
        "chromium": pw.chromium,
        "firefox": pw.firefox,
        "webkit": pw.webkit,
    }
    return browser_map[canonical]


def build_context_options(
    pw: Playwright, config: ContextConfig
) -> Dict[str, Any]:
    """Build BrowserContext options from a ContextConfig.

    If a device is specified, the device descriptor is used as a base
    and any explicit overrides are applied on top.

    Args:
        pw: The Playwright instance.
        config: The context configuration.

    Returns:
        A dictionary of context options suitable for browser.new_context().

    Raises:
        ValueError: If the specified device name is not found.
    """
    options: Dict[str, Any] = {}

    if config.device:
        device_desc = pw.devices.get(config.device)
        if not device_desc:
            available = ", ".join(sorted(pw.devices.keys())[:10])
            raise ValueError(
                f"Device '{config.device}' not found. "
                f"Some available devices: {available}..."
            )
        options.update(device_desc)

    if config.viewport_width and config.viewport_height:
        options["viewport"] = {
            "width": config.viewport_width,
            "height": config.viewport_height,
        }

    if config.color_scheme:
        if config.color_scheme not in ("light", "dark"):
            raise ValueError(
                f"Invalid color scheme '{config.color_scheme}'. Use 'light' or 'dark'."
            )
        options["color_scheme"] = config.color_scheme

    if config.geolocation:
        lat, lon = config.geolocation
        options["geolocation"] = {"latitude": lat, "longitude": lon}
        options["permissions"] = ["geolocation"]

    if config.locale:
        options["locale"] = config.locale

    if config.timezone:
        options["timezone_id"] = config.timezone

    if config.user_agent:
        options["user_agent"] = config.user_agent

    if config.ignore_https_errors:
        options["ignore_https_errors"] = True

    if config.storage_state_path:
        options["storage_state"] = config.storage_state_path

    return options


def launch_browser_and_context(
    pw: Playwright, config: ContextConfig
) -> Tuple[Browser, BrowserContext]:
    """Launch a browser and create a configured context.

    Args:
        pw: The Playwright instance.
        config: Configuration specifying browser, viewport, device, etc.

    Returns:
        A tuple of (Browser, BrowserContext).
    """
    browser_type = resolve_browser_type(pw, config.browser)
    context_options = build_context_options(pw, config)

    launch_options: Dict[str, Any] = {
        "headless": config.headless,
        **config.extra_launch_options,
    }
    if config.channel:
        launch_options["channel"] = config.channel
    if config.proxy_server:
        launch_options["proxy"] = {"server": config.proxy_server}
        if config.proxy_bypass:
            launch_options["proxy"]["bypass"] = config.proxy_bypass

    logger.info(
        "Launching %s (headless=%s)", browser_type.name, config.headless
    )

    if config.user_data_dir:
        context = browser_type.launch_persistent_context(
            config.user_data_dir, **{**launch_options, **context_options}
        )
        browser = context.browser
        logger.info("Launched persistent context with user data dir: %s", config.user_data_dir)
    else:
        browser = browser_type.launch(**launch_options)
        context = browser.new_context(**context_options)
        logger.info("Launched browser with new context.")

    context.set_default_timeout(config.timeout)
    context.set_default_navigation_timeout(config.timeout)

    return browser, context

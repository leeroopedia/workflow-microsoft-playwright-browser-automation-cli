"""Tests for browser context configuration."""

import pytest
from src.browser.context import ContextConfig, BROWSER_ALIASES


class TestContextConfig:
    """Test ContextConfig dataclass defaults and behavior."""

    def test_default_values(self):
        config = ContextConfig()
        assert config.browser == "chromium"
        assert config.headless is True
        assert config.viewport_width == 1280
        assert config.viewport_height == 720
        assert config.timeout == 30000

    def test_custom_values(self):
        config = ContextConfig(
            browser="firefox",
            headless=False,
            viewport_width=800,
            viewport_height=600,
            color_scheme="dark",
            locale="en-GB",
        )
        assert config.browser == "firefox"
        assert config.headless is False
        assert config.color_scheme == "dark"
        assert config.locale == "en-GB"


class TestBrowserAliases:
    """Test browser alias resolution."""

    def test_all_aliases_present(self):
        assert "cr" in BROWSER_ALIASES
        assert "ff" in BROWSER_ALIASES
        assert "wk" in BROWSER_ALIASES
        assert "chromium" in BROWSER_ALIASES
        assert "firefox" in BROWSER_ALIASES
        assert "webkit" in BROWSER_ALIASES

    def test_aliases_resolve_correctly(self):
        assert BROWSER_ALIASES["cr"] == "chromium"
        assert BROWSER_ALIASES["ff"] == "firefox"
        assert BROWSER_ALIASES["wk"] == "webkit"

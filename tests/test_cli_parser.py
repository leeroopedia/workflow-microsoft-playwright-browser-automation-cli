"""Tests for CLI argument parsing."""

import pytest
from src.cli.parser import create_parser


class TestCLIParser:
    """Test CLI argument parsing for all subcommands."""

    def setup_method(self):
        self.parser = create_parser()

    def test_screenshot_command(self):
        args = self.parser.parse_args([
            "screenshot", "https://example.com", "out.png", "--full-page"
        ])
        assert args.command == "screenshot"
        assert args.url == "https://example.com"
        assert args.output == "out.png"
        assert args.full_page is True

    def test_pdf_command(self):
        args = self.parser.parse_args([
            "pdf", "https://example.com", "out.pdf", "--paper-format", "A4"
        ])
        assert args.command == "pdf"
        assert args.url == "https://example.com"
        assert args.output == "out.pdf"
        assert args.paper_format == "A4"

    def test_open_command(self):
        args = self.parser.parse_args(["open", "https://example.com"])
        assert args.command == "open"
        assert args.url == "https://example.com"

    def test_open_command_no_url(self):
        args = self.parser.parse_args(["open"])
        assert args.command == "open"
        assert args.url is None

    def test_install_command(self):
        args = self.parser.parse_args(["install", "chromium", "firefox"])
        assert args.command == "install"
        assert args.browsers == ["chromium", "firefox"]

    def test_install_list(self):
        args = self.parser.parse_args(["install", "--list"])
        assert args.command == "install"
        assert args.list_installed is True

    def test_storage_command(self):
        args = self.parser.parse_args(["storage", "auth.json"])
        assert args.command == "storage"
        assert args.path == "auth.json"

    def test_browser_options(self):
        args = self.parser.parse_args([
            "screenshot", "https://example.com", "out.png",
            "-b", "firefox", "--device", "iPhone 13 Pro",
            "--viewport-size", "375,812", "--color-scheme", "dark",
        ])
        assert args.browser == "firefox"
        assert args.device == "iPhone 13 Pro"
        assert args.viewport_size == "375,812"
        assert args.color_scheme == "dark"

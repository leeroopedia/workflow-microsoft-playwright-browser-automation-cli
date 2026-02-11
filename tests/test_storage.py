"""Tests for authentication state management."""

import json
import tempfile
from pathlib import Path

import pytest
from src.storage.auth_state import load_storage_state, get_storage_summary


class TestLoadStorageState:
    """Test loading storage state files."""

    def test_valid_storage_file(self, tmp_path):
        state = {
            "cookies": [{"name": "session", "domain": ".example.com", "value": "abc"}],
            "origins": [{"origin": "https://example.com", "localStorage": []}],
        }
        path = tmp_path / "auth.json"
        path.write_text(json.dumps(state))

        loaded = load_storage_state(str(path))
        assert len(loaded["cookies"]) == 1
        assert len(loaded["origins"]) == 1

    def test_missing_file_raises(self):
        with pytest.raises(FileNotFoundError):
            load_storage_state("/nonexistent/path/auth.json")

    def test_invalid_json_raises(self, tmp_path):
        path = tmp_path / "bad.json"
        path.write_text("not valid json {{{")

        with pytest.raises(ValueError, match="Invalid JSON"):
            load_storage_state(str(path))

    def test_non_object_raises(self, tmp_path):
        path = tmp_path / "array.json"
        path.write_text("[]")

        with pytest.raises(ValueError, match="must be a JSON object"):
            load_storage_state(str(path))


class TestGetStorageSummary:
    """Test storage summary output."""

    def test_summary_with_valid_file(self, tmp_path):
        state = {
            "cookies": [
                {"name": "a", "domain": ".example.com", "value": "1"},
                {"name": "b", "domain": ".other.com", "value": "2"},
            ],
            "origins": [
                {"origin": "https://example.com", "localStorage": []},
            ],
        }
        path = tmp_path / "auth.json"
        path.write_text(json.dumps(state))

        summary = get_storage_summary(str(path))
        assert summary is not None
        assert "Cookies: 2" in summary
        assert ".example.com" in summary

    def test_summary_returns_none_for_missing(self):
        result = get_storage_summary("/nonexistent/file.json")
        assert result is None

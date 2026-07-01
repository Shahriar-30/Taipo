"""Tests for Settings — JSON storage."""
import json
import os
import tempfile

from taipo.settings import DEFAULT_HOTKEY, Settings


def test_default_settings() -> None:
    """Test that fresh Settings loads defaults."""
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "settings.json")
        s = Settings(path)
        assert s.hotkey == DEFAULT_HOTKEY
        assert s.language == "en"
        assert s.model_size == "tiny"
        assert s.mic_device is None


def test_hotkey_roundtrip() -> None:
    """Test setting and persisting a hotkey."""
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "settings.json")
        s = Settings(path)
        s.hotkey = "<caps_lock>"
        assert s.hotkey == "<caps_lock>"

        # Reload and verify persistence
        s2 = Settings(path)
        assert s2.hotkey == "<caps_lock>"


def test_language_roundtrip_english_only() -> None:
    """Test that language settings are forced to English."""
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "settings.json")
        s = Settings(path)
        s.language = "bn"
        assert s.language == "en"

        s2 = Settings(path)
        assert s2.language == "en"


def test_mic_device_roundtrip() -> None:
    """Test setting and persisting mic device."""
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "settings.json")
        s = Settings(path)
        s.mic_device = 1
        assert s.mic_device == 1

        s2 = Settings(path)
        assert s2.mic_device == 1


def test_corrupt_json_uses_defaults() -> None:
    """Test that corrupt JSON falls back to defaults."""
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "settings.json")
        with open(path, "w") as f:
            f.write("not valid json")
        s = Settings(path)
        assert s.hotkey == DEFAULT_HOTKEY
        assert s.language == "en"


def test_hotkey_display_name_known() -> None:
    """Test display name for known hotkeys."""
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "settings.json")
        s = Settings(path)
        s.hotkey = "<caps_lock>"
        assert s.hotkey_display_name() == "Caps Lock"
        s.hotkey = "<ctrl_r>"
        assert s.hotkey_display_name() == "Right Ctrl"


def test_hotkey_display_name_single_char() -> None:
    """Test display name for single character hotkeys."""
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "settings.json")
        s = Settings(path)
        s.hotkey = "v"
        assert s.hotkey_display_name() == "V"


def test_save_persists_json() -> None:
    """Test that save produces valid JSON on disk."""
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "settings.json")
        s = Settings(path)
        s.hotkey = "<insert>"
        s.language = "bn"
        s.save()

        with open(path) as f:
            data = json.load(f)
        assert data["hotkey"] == "<insert>"
        assert data["language"] == "en"

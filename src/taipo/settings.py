"""Settings — flat JSON storage for V1.

Stores: hotkey binding, mic device, and the English-only transcription model.
Planned upgrade to SQLite later (see decisions.md).
"""

import json
from pathlib import Path
from typing import Any

DEFAULT_SETTINGS_PATH: str = "taipo_settings.json"
DEFAULT_HOTKEY: str = "<ctrl_r>"  # Right Control as default hold-to-talk key


class Settings:
    """Read/write access to application settings."""

    def __init__(self, path: str = DEFAULT_SETTINGS_PATH) -> None:
        self._path = Path(path)
        self._data: dict[str, Any] = self._load()
        self._data["language"] = "en"
        self._data["model_size"] = "tiny"
        self.save()

    # ── Loading / Persistence ───────────────────────────────────────────

    def _load(self) -> dict[str, Any]:
        """Load settings from JSON file, or return defaults if missing/corrupt."""
        if self._path.exists():
            try:
                raw = self._path.read_text(encoding="utf-8")
                return json.loads(raw)
            except (json.JSONDecodeError, OSError):
                pass
        return self._defaults()

    @staticmethod
    def _defaults() -> dict[str, Any]:
        return {
            "hotkey": DEFAULT_HOTKEY,
            "language": "en",
            "model_size": "tiny",
            "mic_device": None,
        }

    def save(self) -> None:
        """Persist current settings to the JSON file."""
        self._path.write_text(
            json.dumps(self._data, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )

    # ── Hotkey ──────────────────────────────────────────────────────────

    @property
    def hotkey(self) -> str:
        return str(self._data.get("hotkey", DEFAULT_HOTKEY))

    @hotkey.setter
    def hotkey(self, value: str) -> None:
        self._data["hotkey"] = value
        self.save()

    # ── Language ────────────────────────────────────────────────────────

    @property
    def language(self) -> str:
        return "en"

    @language.setter
    def language(self, value: str) -> None:
        self._data["language"] = "en"
        self.save()

    # ── Model size ──────────────────────────────────────────────────────

    @property
    def model_size(self) -> str:
        return "tiny"

    @model_size.setter
    def model_size(self, value: str) -> None:
        self._data["model_size"] = "tiny"
        self.save()

    # ── Microphone device ───────────────────────────────────────────────

    @property
    def mic_device(self) -> int | None:
        val = self._data.get("mic_device")
        return int(val) if val is not None else None

    @mic_device.setter
    def mic_device(self, value: int | None) -> None:
        self._data["mic_device"] = value
        self.save()

    # ── Display helpers ─────────────────────────────────────────────────

    def hotkey_display_name(self) -> str:
        """Return a human-readable name for the current hotkey."""
        name_map: dict[str, str] = {
            "<ctrl_l>": "Left Ctrl",
            "<ctrl_r>": "Right Ctrl",
            "<ctrl>": "Ctrl",
            "<shift_l>": "Left Shift",
            "<shift_r>": "Right Shift",
            "<shift>": "Shift",
            "<alt_l>": "Left Alt",
            "<alt_r>": "Right Alt",
            "<alt>": "Alt",
            "<caps_lock>": "Caps Lock",
            "<insert>": "Insert",
            "<delete>": "Delete",
            "<home>": "Home",
            "<end>": "End",
            "<page_up>": "Page Up",
            "<page_down>": "Page Down",
            "<esc>": "Escape",
            "<tab>": "Tab",
            "<enter>": "Enter",
            "<backspace>": "Backspace",
            "<space>": "Space",
            "<f1>": "F1",
            "<f2>": "F2",
            "<f3>": "F3",
            "<f4>": "F4",
            "<f5>": "F5",
            "<f6>": "F6",
            "<f7>": "F7",
            "<f8>": "F8",
            "<f9>": "F9",
            "<f10>": "F10",
            "<f11>": "F11",
            "<f12>": "F12",
            "<left>": "Left Arrow",
            "<right>": "Right Arrow",
            "<up>": "Up Arrow",
            "<down>": "Down Arrow",
            "<print_screen>": "Print Screen",
            "<scroll_lock>": "Scroll Lock",
            "<pause>": "Pause",
            "<menu>": "Menu",
            "<num_lock>": "Num Lock",
        }
        key = self.hotkey
        if key in name_map:
            return name_map[key]
        # Single characters: return uppercased
        if len(key) == 1:
            return key.upper()
        return key

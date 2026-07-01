"""Tests for GlobalHotkey — hold-to-talk capture.

Note: The GlobalHotkey class requires ``pynput``. These tests focus on
the utility functions and basic logic that can be tested without
spinning up an actual OS-level keyboard listener.
"""

from taipo.global_hotkey import (
    _is_keyboard_device,
    hotkey_str_from_key,
    parse_hotkey_str,
)


def test_is_keyboard_device_filters_pointers() -> None:
    """Keyboard filter should accept keyboards and reject mice/touchpads."""
    from evdev import ecodes

    keyboard_caps = {ecodes.EV_KEY: [ecodes.KEY_A, ecodes.KEY_ENTER]}
    mouse_caps = {ecodes.EV_KEY: [ecodes.BTN_MOUSE, ecodes.BTN_LEFT]}

    assert _is_keyboard_device(keyboard_caps) is True
    assert _is_keyboard_device(mouse_caps) is False


def test_parse_special_keys() -> None:
    """Test parsing all known special key strings."""
    from pynput import keyboard

    cases: list[tuple[str, keyboard.Key]] = [
        ("<ctrl_r>", keyboard.Key.ctrl_r),
        ("<ctrl_l>", keyboard.Key.ctrl_l),
        ("<caps_lock>", keyboard.Key.caps_lock),
        ("<insert>", keyboard.Key.insert),
        ("<enter>", keyboard.Key.enter),
        ("<tab>", keyboard.Key.tab),
        ("<space>", keyboard.Key.space),
        ("<esc>", keyboard.Key.esc),
        ("<f1>", keyboard.Key.f1),
        ("<f12>", keyboard.Key.f12),
        ("<left>", keyboard.Key.left),
        ("<right>", keyboard.Key.right),
        ("<up>", keyboard.Key.up),
        ("<down>", keyboard.Key.down),
        ("<delete>", keyboard.Key.delete),
        ("<home>", keyboard.Key.home),
        ("<end>", keyboard.Key.end),
        ("<page_up>", keyboard.Key.page_up),
        ("<page_down>", keyboard.Key.page_down),
        ("<backspace>", keyboard.Key.backspace),
        ("<menu>", keyboard.Key.menu),
        ("<print_screen>", keyboard.Key.print_screen),
        ("<scroll_lock>", keyboard.Key.scroll_lock),
        ("<pause>", keyboard.Key.pause),
        ("<num_lock>", keyboard.Key.num_lock),
    ]
    for key_str, expected in cases:
        result = parse_hotkey_str(key_str)
        assert result == expected, f"{key_str} -> {result} != {expected}"


def test_parse_char_key() -> None:
    """Test parsing a single character key."""
    from pynput import keyboard

    result = parse_hotkey_str("a")
    assert isinstance(result, keyboard.KeyCode)
    assert result.char == "a"


def test_parse_uppercase_char() -> None:
    """Test parsing an uppercase character is lowered."""
    from pynput import keyboard

    result = parse_hotkey_str("V")
    assert isinstance(result, keyboard.KeyCode)
    assert result.char == "v"


def test_hotkey_str_from_key_special() -> None:
    """Test converting special keys back to strings."""
    from pynput import keyboard

    cases: list[tuple[keyboard.Key, str]] = [
        (keyboard.Key.ctrl_r, "<ctrl_r>"),
        (keyboard.Key.caps_lock, "<caps_lock>"),
        (keyboard.Key.insert, "<insert>"),
        (keyboard.Key.enter, "<enter>"),
        (keyboard.Key.f1, "<f1>"),
        (keyboard.Key.left, "<left>"),
    ]
    for key, expected in cases:
        result = hotkey_str_from_key(key)
        assert result == expected, f"{key} -> {result} != {expected}"


def test_hotkey_str_from_key_char() -> None:
    """Test converting KeyCode back to string."""
    from pynput import keyboard

    key = keyboard.KeyCode.from_char("a")
    result = hotkey_str_from_key(key)
    assert result == "a"


def test_hotkey_str_from_key_none() -> None:
    """Test None returns '<unknown>'."""
    assert hotkey_str_from_key(None) == "<unknown>"

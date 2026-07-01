"""Global hotkey — hold-to-talk capture.

On X11/Windows/macOS: uses pynput.keyboard.Listener (works globally).
On Wayland (Linux): uses evdev (reads /dev/input/* directly) for system-wide
key capture, since pynput is restricted by the Wayland compositor.

Configurable key combo stored in Settings.
keydown → start recording, keyup → stop + transcribe.
"""

import select
import threading
from typing import Callable, Optional

from pynput import keyboard

from taipo.platform_utils import is_wayland

# ---------------------------------------------------------------------------
# Constants: key code mappings for evdev (Wayland path)
# ---------------------------------------------------------------------------
# Scancode → key name mapping for common keys used as hotkeys.
# Full list: /usr/include/linux/input-event-codes.h
_EVDEV_KEY_MAP: dict[int, str] = {
    # Modifiers
    29: "<ctrl_l>",
    97: "<ctrl_r>",
    42: "<shift_l>",
    54: "<shift_r>",
    56: "<alt_l>",
    100: "<alt_r>",
    # Special
    58: "<caps_lock>",
    14: "<backspace>",
    15: "<tab>",
    28: "<enter>",
    57: "<space>",
    1: "<esc>",
    # F-keys
    59: "<f1>",
    60: "<f2>",
    61: "<f3>",
    62: "<f4>",
    63: "<f5>",
    64: "<f6>",
    65: "<f7>",
    66: "<f8>",
    67: "<f9>",
    68: "<f10>",
    87: "<f11>",
    88: "<f12>",
    # Navigation
    102: "<home>",
    107: "<end>",
    104: "<page_up>",
    109: "<page_down>",
    105: "<left>",
    106: "<right>",
    103: "<up>",
    108: "<down>",
    110: "<insert>",
    111: "<delete>",
    # Numpad
    69: "<num_lock>",
    71: "<kp_7>",
    72: "<kp_8>",
    73: "<kp_9>",
    75: "<kp_4>",
    76: "<kp_5>",
    77: "<kp_6>",
    79: "<kp_1>",
    80: "<kp_2>",
    81: "<kp_3>",
    82: "<kp_0>",
}

# Reverse: key name → scancode
_EVDEV_REVERSE: dict[str, int] = {v: k for k, v in _EVDEV_KEY_MAP.items()}
# Common alphanumeric keys (lowercase a-z = 30-55, 0-9 = 11-20, minus/equals etc)
for i, ch in enumerate("qwertyuiop"):
    _EVDEV_REVERSE[ch] = 16 + i
    _EVDEV_KEY_MAP[16 + i] = ch
for i, ch in enumerate("asdfghjkl"):
    _EVDEV_REVERSE[ch] = 30 + i
    _EVDEV_KEY_MAP[30 + i] = ch
for i, ch in enumerate("zxcvbnm"):
    _EVDEV_REVERSE[ch] = 44 + i
    _EVDEV_KEY_MAP[44 + i] = ch
for i in range(10):
    _EVDEV_REVERSE[str(i)] = 11 + i + 1  # noqa
    _EVDEV_KEY_MAP[11 + i + 1] = str(i)  # noqa


# ---------------------------------------------------------------------------
# Public helpers (shared by both backends)
# ---------------------------------------------------------------------------

def parse_hotkey_str(key_str: str) -> keyboard.Key | keyboard.KeyCode:
    """Parse a hotkey string like ``<ctrl_r>`` to a pynput key object.

    Supports:
    - Special keys in angle brackets: ``<ctrl_r>``, ``<caps_lock>``, ``<insert>``, etc.
    - Single characters: ``a``, ``1``, ``/``, etc.
    """
    special: dict[str, keyboard.Key] = {
        "<ctrl_l>": keyboard.Key.ctrl_l,
        "<ctrl_r>": keyboard.Key.ctrl_r,
        "<ctrl>": keyboard.Key.ctrl,
        "<shift_l>": keyboard.Key.shift_l,
        "<shift_r>": keyboard.Key.shift_r,
        "<shift>": keyboard.Key.shift,
        "<alt_l>": keyboard.Key.alt_l,
        "<alt_r>": keyboard.Key.alt_r,
        "<alt>": keyboard.Key.alt,
        "<cmd>": keyboard.Key.cmd,
        "<cmd_l>": keyboard.Key.cmd_l,
        "<cmd_r>": keyboard.Key.cmd_r,
        "<caps_lock>": keyboard.Key.caps_lock,
        "<insert>": keyboard.Key.insert,
        "<delete>": keyboard.Key.delete,
        "<home>": keyboard.Key.home,
        "<end>": keyboard.Key.end,
        "<page_up>": keyboard.Key.page_up,
        "<page_down>": keyboard.Key.page_down,
        "<esc>": keyboard.Key.esc,
        "<tab>": keyboard.Key.tab,
        "<enter>": keyboard.Key.enter,
        "<backspace>": keyboard.Key.backspace,
        "<space>": keyboard.Key.space,
        "<f1>": keyboard.Key.f1,
        "<f2>": keyboard.Key.f2,
        "<f3>": keyboard.Key.f3,
        "<f4>": keyboard.Key.f4,
        "<f5>": keyboard.Key.f5,
        "<f6>": keyboard.Key.f6,
        "<f7>": keyboard.Key.f7,
        "<f8>": keyboard.Key.f8,
        "<f9>": keyboard.Key.f9,
        "<f10>": keyboard.Key.f10,
        "<f11>": keyboard.Key.f11,
        "<f12>": keyboard.Key.f12,
        "<left>": keyboard.Key.left,
        "<right>": keyboard.Key.right,
        "<up>": keyboard.Key.up,
        "<down>": keyboard.Key.down,
        "<print_screen>": keyboard.Key.print_screen,
        "<scroll_lock>": keyboard.Key.scroll_lock,
        "<pause>": keyboard.Key.pause,
        "<menu>": keyboard.Key.menu,
        "<num_lock>": keyboard.Key.num_lock,
    }
    if key_str in special:
        return special[key_str]
    # Single character (lowercase for consistency with pynput)
    return keyboard.KeyCode.from_char(key_str.lower())


def hotkey_str_from_key(key: keyboard.Key | keyboard.KeyCode | None) -> str:
    """Convert a pynput key object back to a hotkey store string.

    Returns something like ``<ctrl_r>`` or ``a``.
    """
    if key is None:
        return "<unknown>"

    # Reverse mapping for special keys
    reverse_special: dict[keyboard.Key, str] = {
        keyboard.Key.ctrl_l: "<ctrl_l>",
        keyboard.Key.ctrl_r: "<ctrl_r>",
        keyboard.Key.ctrl: "<ctrl>",
        keyboard.Key.shift_l: "<shift_l>",
        keyboard.Key.shift_r: "<shift_r>",
        keyboard.Key.shift: "<shift>",
        keyboard.Key.alt_l: "<alt_l>",
        keyboard.Key.alt_r: "<alt_r>",
        keyboard.Key.alt: "<alt>",
        keyboard.Key.cmd: "<cmd>",
        keyboard.Key.cmd_l: "<cmd_l>",
        keyboard.Key.cmd_r: "<cmd_r>",
        keyboard.Key.caps_lock: "<caps_lock>",
        keyboard.Key.insert: "<insert>",
        keyboard.Key.delete: "<delete>",
        keyboard.Key.home: "<home>",
        keyboard.Key.end: "<end>",
        keyboard.Key.page_up: "<page_up>",
        keyboard.Key.page_down: "<page_down>",
        keyboard.Key.esc: "<esc>",
        keyboard.Key.tab: "<tab>",
        keyboard.Key.enter: "<enter>",
        keyboard.Key.backspace: "<backspace>",
        keyboard.Key.space: "<space>",
        keyboard.Key.f1: "<f1>",
        keyboard.Key.f2: "<f2>",
        keyboard.Key.f3: "<f3>",
        keyboard.Key.f4: "<f4>",
        keyboard.Key.f5: "<f5>",
        keyboard.Key.f6: "<f6>",
        keyboard.Key.f7: "<f7>",
        keyboard.Key.f8: "<f8>",
        keyboard.Key.f9: "<f9>",
        keyboard.Key.f10: "<f10>",
        keyboard.Key.f11: "<f11>",
        keyboard.Key.f12: "<f12>",
        keyboard.Key.left: "<left>",
        keyboard.Key.right: "<right>",
        keyboard.Key.up: "<up>",
        keyboard.Key.down: "<down>",
        keyboard.Key.print_screen: "<print_screen>",
        keyboard.Key.scroll_lock: "<scroll_lock>",
        keyboard.Key.pause: "<pause>",
        keyboard.Key.menu: "<menu>",
        keyboard.Key.num_lock: "<num_lock>",
    }

    if key in reverse_special:
        return reverse_special[key]

    # KeyCode — return the character
    if isinstance(key, keyboard.KeyCode) and key.char is not None:
        return key.char.lower()

    return str(key)


# ---------------------------------------------------------------------------
# Wayland hotkey listener (evdev)
# ---------------------------------------------------------------------------


def _is_keyboard_device(capabilities: dict) -> bool:
    """Return True when evdev capabilities look like a keyboard, not a pointer."""
    try:
        from evdev import ecodes
    except ImportError:
        return False

    keys = capabilities.get(ecodes.EV_KEY, [])
    if ecodes.KEY_A not in keys:
        return False
    # Mice and touchpads expose button keys but not full letter keys.
    if ecodes.BTN_MOUSE in keys:
        return False
    return True


class _WaylandHotkeyListener:
    """Global hotkey listener using ``evdev`` to read /dev/input/ devices.

    Uses a background thread that polls keyboard input devices and fires
    ``on_activate`` / ``on_deactivate`` when the configured hotkey is
    pressed/released.

    Requires the evdev Python package and read access to /dev/input/
    (user must be in the ``input`` group).
    """

    def __init__(
        self,
        hotkey_scancode: int,
        on_activate: Callable[[], None],
        on_deactivate: Callable[[], None],
    ) -> None:
        self._scancode = hotkey_scancode
        self._on_activate = on_activate
        self._on_deactivate = on_deactivate
        self._thread: Optional[threading.Thread] = None
        self._stop_event = threading.Event()
        self._pressed: bool = False

    def start(self) -> None:
        """Start the evdev listener in a background thread."""
        if self._thread is not None and self._thread.is_alive():
            return
        self._stop_event.clear()
        self._thread = threading.Thread(
            target=self._run,
            daemon=True,
            name="wayland-hotkey",
        )
        self._thread.start()

    def stop(self) -> None:
        """Stop the evdev listener."""
        self._stop_event.set()
        if self._thread is not None:
            self._thread.join(timeout=2.0)
            self._thread = None
        self._pressed = False

    def _run(self) -> None:
        """Background loop: open all keyboard devices and poll for events."""
        try:
            from evdev import InputDevice, ecodes, list_devices
        except ImportError:
            print(
                "[hotkey] evdev not installed — Wayland hotkeys won't work. "
                "Install with: pip install evdev" if is_wayland() else "",
                flush=True,
            )
            return

        devices: list[InputDevice] = []
        for path in list_devices():
            try:
                device = InputDevice(path)
                if not _is_keyboard_device(device.capabilities()):
                    device.close()
                    continue
                devices.append(device)
            except (PermissionError, OSError):
                continue  # Skip devices we can't read

        if not devices:
            print(
                "[hotkey] No accessible input devices found on Wayland. "
                "Ensure your user is in the 'input' group: sudo usermod -aG input $USER",
                flush=True,
            )
            return

        # Main polling loop
        try:
            while not self._stop_event.is_set():
                # Use a short timeout so stop_event is checked regularly
                r, _w, _x = select.select(devices, [], [], 0.1)
                for device in r:
                    for event in device.read():
                        if event.type != ecodes.EV_KEY:
                            continue
                        if event.code != self._scancode:
                            continue
                        if event.value == 1 and not self._pressed:  # keydown
                            self._pressed = True
                            self._on_activate()
                        elif event.value == 0 and self._pressed:  # keyup
                            self._pressed = False
                            self._on_deactivate()
        finally:
            for device in devices:
                try:
                    device.close()
                except OSError:
                    pass



# ---------------------------------------------------------------------------
# Main GlobalHotkey class
# ---------------------------------------------------------------------------


class GlobalHotkey:
    """Listens for the configured hotkey and signals start/stop recording.

    Hold-to-talk model: keydown -> ``on_activate()``, keyup -> ``on_deactivate()``.

    Automatically chooses the backend:
    - X11 / Windows / macOS: ``pynput.keyboard.Listener`` (background thread)
    - Wayland (Linux): ``evdev`` reading /dev/input/ directly
    """

    def __init__(
        self,
        hotkey_str: str,
        on_activate: Callable[[], None],
        on_deactivate: Callable[[], None],
    ) -> None:
        self._hotkey_str = hotkey_str
        self._on_activate = on_activate
        self._on_deactivate = on_deactivate

        self._use_wayland = is_wayland()

        if self._use_wayland:
            self._hotkey_scancode = _evdev_scancode_for(hotkey_str)
            self._listener: keyboard.Listener | None = None
        else:
            self._hotkey_key = parse_hotkey_str(hotkey_str)
            self._listener: keyboard.Listener | None = None

        self._pressed: bool = False
        self._wayland_listener: Optional[_WaylandHotkeyListener] = None

    # -- Lifecycle -------------------------------------------------------

    def start(self) -> None:
        """Start the global keyboard listener in a background thread."""
        if self._use_wayland:
            if self._wayland_listener is not None:
                return
            self._wayland_listener = _WaylandHotkeyListener(
                hotkey_scancode=self._hotkey_scancode,
                on_activate=self._on_activate,
                on_deactivate=self._on_deactivate,
            )
            self._wayland_listener.start()
        else:
            if self._listener is not None:
                return  # already running
            self._listener = keyboard.Listener(
                on_press=self._on_press,
                on_release=self._on_release,
            )
            self._listener.start()

    def stop(self) -> None:
        """Stop the global keyboard listener."""
        if self._use_wayland:
            if self._wayland_listener is not None:
                self._wayland_listener.stop()
                self._wayland_listener = None
        else:
            if self._listener is not None:
                self._listener.stop()
                self._listener = None
        self._pressed = False

    @property
    def running(self) -> bool:
        """Whether the listener is currently active."""
        if self._use_wayland:
            return (
                self._wayland_listener is not None
                and self._wayland_listener._thread is not None
                and self._wayland_listener._thread.is_alive()
            )
        return self._listener is not None and self._listener.running

    # -- Hotkey change ---------------------------------------------------

    @property
    def hotkey_str(self) -> str:
        """Current hotkey string."""
        return self._hotkey_str

    def update_hotkey(self, new_hotkey_str: str) -> None:
        """Change the hotkey binding at runtime.

        Takes effect immediately - no need to restart the listener.
        """
        self._hotkey_str = new_hotkey_str
        was_running = self.running
        self.stop()

        if self._use_wayland:
            self._hotkey_scancode = _evdev_scancode_for(new_hotkey_str)
        else:
            self._hotkey_key = parse_hotkey_str(new_hotkey_str)

        # Release any held state so we don't get stuck
        if self._pressed:
            self._pressed = False
            self._on_deactivate()

        if was_running:
            self.start()

    # -- Internal handlers (pynput path only) -----------------------------

    def _on_press(self, key: keyboard.Key | keyboard.KeyCode | None) -> None:
        """Called by pynput when any key is pressed."""
        try:
            if key == self._hotkey_key and not self._pressed:
                self._pressed = True
                self._on_activate()
        except Exception as exc:
            print("[hotkey] on_press callback failed:", repr(exc), flush=True)

    def _on_release(self, key: keyboard.Key | keyboard.KeyCode | None) -> None:
        """Called by pynput when any key is released."""
        try:
            if key == self._hotkey_key and self._pressed:
                self._pressed = False
                self._on_deactivate()
        except Exception as exc:
            print("[hotkey] on_release callback failed:", repr(exc), flush=True)


# ---------------------------------------------------------------------------
# Helper: hotkey string → evdev scancode
# ---------------------------------------------------------------------------

def _evdev_scancode_for(hotkey_str: str) -> int:
    """Convert a hotkey store string to an evdev scancode.

    Raises ``ValueError`` if the key is not in the mapping.
    """
    try:
        return _EVDEV_REVERSE[hotkey_str]
    except KeyError:
        # If it's a single character, try it directly
        if len(hotkey_str) == 1:
            char_lower = hotkey_str.lower()
            if char_lower in _EVDEV_REVERSE:
                return _EVDEV_REVERSE[char_lower]
        print(
            f"[hotkey] Warning: key '{hotkey_str}' not mapped for Wayland. "
            "Falling back to <ctrl_l> (29).",
            flush=True,
        )
        return 29  # fallback to left ctrl
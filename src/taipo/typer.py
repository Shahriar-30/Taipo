"""Typer — direct text injection into the focused app.

Uses pynput.keyboard.Controller on X11/Windows/macOS.
Falls back to ydotool on Wayland (Linux).
"""

import os
import pwd
import shlex
import shutil
import subprocess
import time

from pynput.keyboard import Controller as KeyboardController

from taipo.platform_utils import is_wayland

_SETUP_WARNED = False
_ENSURE_ATTEMPTED = False


class YdotoolNotFoundError(RuntimeError):
    """Raised when ydotool is required but not installed on the system."""


def _candidate_ydotool_sockets() -> list[str]:
    """Return likely ydotoold socket paths, highest priority first."""
    candidates: list[str] = []
    env_socket = os.environ.get("YDOTOOL_SOCKET")
    if env_socket:
        candidates.append(env_socket)
    candidates.extend(
        [
            f"/run/user/{os.getuid()}/.ydotool_socket",
            "/tmp/.ydotool_socket",
            "/tmp/ydotool.sock",
        ]
    )
    return candidates


def resolve_ydotool_socket() -> str | None:
    """Return the first existing, writable ydotoold socket path."""
    for path in _candidate_ydotool_sockets():
        if os.path.exists(path) and os.access(path, os.W_OK):
            return path
    return None


def socket_permission_issue() -> str | None:
    """Return a socket path that exists but the current user cannot write to."""
    for path in _candidate_ydotool_sockets():
        if os.path.exists(path) and not os.access(path, os.W_OK):
            return path
    return None


def is_ydotoold_available() -> bool:
    """Return True when ydotoold is reachable via a writable socket."""
    return resolve_ydotool_socket() is not None


def _default_ydotool_socket() -> str:
    """Return the configured or default ydotoold socket path."""
    return os.environ.get("YDOTOOL_SOCKET", "/tmp/.ydotool_socket")


def ensure_ydotoold() -> bool:
    """Start ydotoold via pkexec when missing. Returns True if the socket is ready."""
    global _ENSURE_ATTEMPTED

    if is_ydotoold_available():
        socket = resolve_ydotool_socket()
        if socket is not None:
            os.environ["YDOTOOL_SOCKET"] = socket
        return True

    if _ENSURE_ATTEMPTED:
        return False
    _ENSURE_ATTEMPTED = True

    if shutil.which("ydotoold") is None or shutil.which("pkexec") is None:
        return False

    uid = os.getuid()
    gid = os.getgid()
    socket_path = _default_ydotool_socket()
    user = pwd.getpwuid(uid).pw_name

    blocked_socket = socket_permission_issue()
    if blocked_socket is not None:
        try:
            subprocess.run(
                ["pkexec", "chown", f"{user}:{user}", blocked_socket],
                capture_output=True,
                check=False,
                timeout=30,
            )
        except (OSError, subprocess.TimeoutExpired):
            return False
        if is_ydotoold_available():
            os.environ["YDOTOOL_SOCKET"] = resolve_ydotool_socket() or blocked_socket
            return True

    start_cmd = (
        "pkill ydotoold 2>/dev/null || true; "
        f"rm -f {shlex.quote(socket_path)}; "
        f"ydotoold --socket-path={shlex.quote(socket_path)} "
        f"--socket-own={uid}:{gid} &"
    )
    try:
        subprocess.run(
            ["pkexec", "bash", "-c", start_cmd],
            capture_output=True,
            check=False,
            timeout=30,
        )
    except (OSError, subprocess.TimeoutExpired):
        return False
    time.sleep(1)

    if os.path.exists(socket_path) and not os.access(socket_path, os.W_OK):
        try:
            subprocess.run(
                ["pkexec", "chown", f"{user}:{user}", socket_path],
                capture_output=True,
                check=False,
                timeout=30,
            )
        except (OSError, subprocess.TimeoutExpired):
            return False

    if is_ydotoold_available():
        socket = resolve_ydotool_socket()
        if socket is not None:
            os.environ["YDOTOOL_SOCKET"] = socket
        return True

    return False


def _print_ydotool_setup_help() -> None:
    """Print one-time setup instructions for Wayland text injection."""
    global _SETUP_WARNED
    if _SETUP_WARNED:
        return
    _SETUP_WARNED = True

    uid = os.getuid()
    gid = os.getgid()
    socket_path = os.environ.get("YDOTOOL_SOCKET", "/tmp/.ydotool_socket")
    blocked_socket = socket_permission_issue()
    if blocked_socket is not None:
        lines = [
            "[typer] ydotoold is running but its socket is not writable.",
            f"  Socket: {blocked_socket}",
            "  Reset the daemon:",
            "    sudo pkill ydotoold",
            f"    sudo rm -f {blocked_socket}",
            (
                f"    sudo ydotoold --socket-path={blocked_socket} "
                f"--socket-own={uid}:{gid} &"
            ),
            f"    sudo chown $(id -un):$(id -gn) {blocked_socket}",
            f"    ls -la {blocked_socket}  # should be owned by you, not root",
            "  Or run: ./scripts/setup-wayland.sh",
            "  Then restart Taipo.",
        ]
        print("\n".join(lines), flush=True)
        return

    lines = ["[typer] Wayland text injection needs ydotoold running."]
    if _ENSURE_ATTEMPTED:
        lines.append(
            "  Taipo tried to start ydotoold via pkexec but it is still unavailable."
        )
        lines.append("  Approve the system password prompt when Taipo starts, or run:")
    if shutil.which("ydotool") is None:
        lines.append("  Install client: sudo apt install ydotool")
    if shutil.which("ydotoold") is None:
        lines.append("  Install daemon: sudo apt install ydotoold")
    lines.extend(
        [
            "  Or run: ./scripts/setup-wayland.sh",
            "  Manual start:",
            (
                f"    sudo ydotoold --socket-path={socket_path} "
                f"--socket-own={uid}:{gid} &"
            ),
            "  Persist socket for your shell (add to ~/.profile):",
            f"    export YDOTOOL_SOCKET={socket_path}",
            "  Then restart Taipo.",
        ]
    )
    print("\n".join(lines), flush=True)


class Typer:
    """Types transcribed text into the currently focused application.

    Automatically selects the backend based on the detected display server:
    - Wayland → ydotool type via subprocess (requires ydotoold)
    - X11 / other → pynput.keyboard.Controller
    """

    def __init__(self) -> None:
        self._controller = KeyboardController()
        self._use_ydotool = is_wayland()
        if self._use_ydotool and not ensure_ydotoold():
            _print_ydotool_setup_help()

    # -- Public API -------------------------------------------------------

    def type_text(self, text: str) -> bool:
        """Type *text* into the currently focused application.

        Args:
            text: The string to type. Newlines, tabs, and special characters
                  are handled according to the backend's capabilities.

        Returns:
            True when text was injected (or there was nothing to type).
        """
        if not text:
            return True

        if self._use_ydotool:
            return self._type_via_ydotool(text)
        self._type_via_pynput(text)
        return True

    # -- Backend: ydotool (Wayland) ---------------------------------------

    @staticmethod
    def _type_via_ydotool(text: str) -> bool:
        """Type text by shelling out to ``ydotool type``.

        Requires ``ydotoold`` to be running. Without it, ydotool aborts while
        trying to open ``/dev/uinput`` directly.
        """
        if shutil.which("ydotool") is None:
            _print_ydotool_setup_help()
            return False

        if not ensure_ydotoold():
            _print_ydotool_setup_help()
            return False

        env = os.environ.copy()
        socket = resolve_ydotool_socket()
        if socket is not None:
            env["YDOTOOL_SOCKET"] = socket

        try:
            proc = subprocess.run(
                ["ydotool", "type", "--", text],
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
        except OSError as exc:
            print(f"[typer] ydotool type failed: {exc}", flush=True)
            return False

        if proc.returncode != 0:
            message = proc.stderr.strip() or proc.stdout.strip() or "unknown error"
            print(f"[typer] ydotool type failed: {message}", flush=True)
            return False

        return True

    # -- Backend: pynput (X11 / Windows / macOS) --------------------------

    def _type_via_pynput(self, text: str) -> None:
        """Type text using ``pynput.keyboard.Controller``.

        This works on X11 (Linux), Windows, and macOS where synthetic input
        is allowed.
        """
        self._controller.type(text)

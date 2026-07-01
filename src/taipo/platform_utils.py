"""Platform detection utilities for Wayland vs X11."""

import grp
import os
import pwd
import shlex
import sys
from typing import Literal


def detect_display_server() -> Literal["wayland", "x11", "unknown"]:
    """Detect whether the system is running Wayland or X11.

    Returns:
        "wayland" if WAYLAND_DISPLAY is set,
        "x11" if DISPLAY is set (and WAYLAND_DISPLAY is not),
        "unknown" otherwise.
    """
    if os.environ.get("WAYLAND_DISPLAY"):
        return "wayland"
    if os.environ.get("DISPLAY"):
        return "x11"
    return "unknown"


def is_wayland() -> bool:
    """Convenience check for Wayland."""
    return detect_display_server() == "wayland"


def needs_input_group_refresh() -> bool:
    """Return True when the user is in ``input`` but this process is not."""
    if not is_wayland():
        return False
    if os.environ.get("TAIPO_INPUT_GROUP"):
        return False
    try:
        input_group = grp.getgrnam("input")
    except KeyError:
        return False
    if input_group.gr_gid in os.getgroups():
        return False
    username = pwd.getpwuid(os.getuid()).pw_name
    return username in input_group.gr_mem


def relaunch_with_input_group() -> None:
    """Re-exec under the ``input`` group so evdev can read keyboard devices."""
    if os.path.basename(sys.argv[0]) == "__main__.py":
        argv = [sys.executable, "-m", "taipo"]
    else:
        argv = list(sys.argv)
    quoted_argv = " ".join(shlex.quote(arg) for arg in argv)
    os.execvp(
        "sg",
        [
            "sg",
            "input",
            "-c",
            f"TAIPO_INPUT_GROUP=1 exec {quoted_argv}",
        ],
    )
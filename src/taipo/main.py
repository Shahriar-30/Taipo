"""Taipo entry point — launches Background Service + Dashboard control center.

Initialises Settings, starts the global hotkey listener via BackgroundService,
and opens the Dashboard window for configuration.
"""

import atexit
import tkinter as tk

from taipo.background_service import BackgroundService
from taipo.dashboard import Dashboard
from taipo.platform_utils import needs_input_group_refresh, relaunch_with_input_group


def main() -> None:
    """Launch Taipo: start background service, open Dashboard control center."""
    if needs_input_group_refresh():
        relaunch_with_input_group()

    root = tk.Tk()
    root.withdraw()
    tk._default_root = root

    service = BackgroundService()
    service.start()

    # Ensure clean shutdown
    atexit.register(service.stop)

    dashboard = Dashboard(service=service)
    dashboard.open()

    # When Dashboard closes, stop the service
    service.stop()


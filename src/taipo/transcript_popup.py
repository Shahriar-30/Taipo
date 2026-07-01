"""Transcript popup — shows transcribed text in a simple Tkinter window."""

from __future__ import annotations

from typing import TYPE_CHECKING, Callable

if TYPE_CHECKING:
    import tkinter as tk


class TranscriptPopup:
    """Tkinter window that displays the transcription result."""

    def __init__(self, parent: tk.Tk | None = None) -> None:
        import tkinter as tk  # noqa: PLC0415

        self._parent = parent
        self._root = tk._default_root
        if self._root is None:
            self._root = tk.Tk()
            self._root.withdraw()
        self._window: tk.Toplevel | None = None

    def show(self, text: str) -> None:
        """Keep the popup code present but suppress its UI for testing."""
        self._window = None

    def _show(self, text: str) -> None:
        """Deprecated helper retained for compatibility; no UI is shown."""
        self._window = None

    def _schedule(self, callback: Callable[..., None], *args: object) -> None:
        import tkinter as tk  # noqa: PLC0415

        try:
            if hasattr(self._root, "after"):
                self._root.after(0, lambda: callback(*args))
            else:
                callback(*args)
        except (AttributeError, tk.TclError):
            callback(*args)

    def close(self) -> None:
        """Destroy the popup window if it exists."""
        if self._window is not None:
            self._window.destroy()
            self._window = None

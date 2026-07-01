"""Floating bar — minimal overlay during recording, loading, and errors.

Bottom-center, frameless, non-focusable Tkinter Toplevel.
"""
import tkinter as tk
from typing import Callable


class FloatingBar:
    """Tkinter overlay that shows recording or transcribing state.

    Styled with Neubrutalism tokens (see ui-context.md).
    """

    def __init__(self) -> None:
        self._root = tk._default_root
        if self._root is None:
            self._root = tk.Tk()
            self._root.withdraw()
        self._window = tk.Toplevel(self._root)
        self._window.overrideredirect(True)
        self._window.attributes("-topmost", True)
        try:
            self._window.attributes("-disabled", True)
        except tk.TclError:
            # Some Tk builds do not support the -disabled attribute.
            pass
        self._window.config(bg="#1A1A2E")

        self._content = tk.Frame(
            self._window,
            bg="#EF476F",
            highlightbackground="#1A1A2E",
            highlightcolor="#1A1A2E",
            highlightthickness=3,
        )
        self._content.grid(row=0, column=0, padx=(0, 6), pady=(0, 6))

        self._label = tk.Label(
            self._content,
            text="Recording...",
            font=("Helvetica", 14, "bold"),
            bg="#EF476F",
            fg="#1A1A2E",
            padx=20,
            pady=8,
        )
        self._label.pack()
        self._window.withdraw()

    def show(
        self,
        text: str = "Recording...",
        color: str = "#EF476F",
    ) -> None:
        """Display the bar with the given status text and background color."""
        self._schedule(self._show, text, color)

    def _show(self, text: str, color: str) -> None:
        """Update the floating bar content on the Tk event loop thread."""
        self._content.config(bg=color)
        self._label.config(bg=color, text=text)
        self._window.deiconify()
        self._window.update_idletasks()
        width = self._window.winfo_reqwidth()
        height = self._window.winfo_reqheight()
        screen_width = self._window.winfo_screenwidth()
        screen_height = self._window.winfo_screenheight()
        x = (screen_width - width) // 2
        y = screen_height - height - 40
        self._window.geometry(f"{width}x{height}+{x}+{y}")

    def hide(self) -> None:
        """Hide the floating bar."""
        self._schedule(self._hide)

    def _schedule(self, callback: Callable[..., None], *args: object) -> None:
        """Queue Tk work onto the root window's event loop."""
        try:
            self._root.after(0, lambda: callback(*args))
        except tk.TclError:
            callback(*args)

    def _hide(self) -> None:
        """Hide the floating bar from the Tk event loop thread."""
        self._window.withdraw()

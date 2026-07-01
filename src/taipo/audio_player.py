"""Audio player — simple playback window for verifying recorder output.

Testing-only component.

Note: sounddevice is imported lazily inside methods to avoid failing at
module load time when the PortAudio runtime library is missing.
"""
from __future__ import annotations

import threading
from pathlib import Path
from typing import TYPE_CHECKING, Callable, Optional

if TYPE_CHECKING:
    import numpy as np
    import sounddevice as sd  # type: ignore[import-untyped]
    import tkinter as tk


class AudioPlayer:
    """Tkinter window that plays back recorded audio for manual verification."""

    def __init__(self, parent: tk.Tk | None = None) -> None:
        import tkinter as tk  # noqa: PLC0415

        self._parent = parent
        self._root = tk._default_root
        if self._root is None:
            self._root = tk.Tk()
            self._root.withdraw()
        self._window: tk.Toplevel | None = None
        self._current_path: Path | None = None
        self._audio_data: np.ndarray | None = None
        self._sample_rate: int = 16000
        self._playing = False

    def show(self, path: Path) -> None:
        """Keep the audio-player code present but suppress its UI for testing."""
        self._current_path = path
        self._window = None
        self._load_wav()

    def _show(self, path: Path) -> None:
        """Deprecated helper retained for compatibility; no UI is shown."""
        self._current_path = path
        self._window = None
        self._load_wav()

    def _schedule(self, callback: Callable[..., None], *args: object) -> None:
        import tkinter as tk  # noqa: PLC0415

        try:
            if hasattr(self._root, "after"):
                self._root.after(0, lambda: callback(*args))
            else:
                callback(*args)
        except (AttributeError, tk.TclError):
            callback(*args)

    def _load_wav(self) -> None:
        import wave as _wave  # noqa: PLC0415

        if self._current_path is None:
            return
        try:
            with _wave.open(str(self._current_path), "rb") as wf:
                self._sample_rate = wf.getframerate()
                frames = wf.readframes(wf.getnframes())
                import numpy as np  # noqa: PLC0415

                self._audio_data = np.frombuffer(frames, dtype=np.int16)
                if wf.getnchannels() == 2:
                    self._audio_data = self._audio_data.reshape(-1, 2)
                else:
                    self._audio_data = self._audio_data.reshape(-1, 1)
        except (FileNotFoundError, OSError):
            self._audio_data = None

    def _play(self) -> None:
        if self._audio_data is None or self._playing:
            return
        self._playing = True

        def _run() -> None:
            try:
                import sounddevice as sd  # noqa: PLC0415

                sd.play(self._audio_data, self._sample_rate, blocking=True)
            except Exception:
                pass
            finally:
                self._playing = False

        threading.Thread(target=_run, daemon=True).start()

    def _stop(self) -> None:
        import sounddevice as sd  # noqa: PLC0415

        sd.stop()
        self._playing = False

    def close(self) -> None:
        self._stop()
        if self._window is not None:
            self._window.destroy()
            self._window = None

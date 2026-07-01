"""Background service — owns the lifecycle of all components.

Always-running loop kept alive via pystray tray icon.
Runs regardless of whether the Dashboard window is open.
"""

from typing import Callable

from taipo.global_hotkey import GlobalHotkey
from taipo.settings import Settings
from taipo.recorder import Recorder
from taipo.floating_bar import FloatingBar
from taipo.audio_player import AudioPlayer
from taipo.transcriber import Transcriber, TranscriptionError
from taipo.transcript_popup import TranscriptPopup
from taipo.typer import Typer

_BAR_RECORDING = ("Recording...", "#EF476F")
_BAR_LOADING = ("Loading...", "#FFD166")
_BAR_ERROR = ("Error", "#E63946")


class BackgroundService:
    """Manages the hotkey listener, recorder, transcriber, and typer.

    Sits at the center of all components — owns Settings, owns GlobalHotkey,
    and owns Recorder, FloatingBar, and AudioPlayer.
    """

    def __init__(self, settings: Settings | None = None) -> None:
        self._running = False
        self._settings: Settings = settings if settings is not None else Settings()

        self._recorder = Recorder(device=self._settings.mic_device)
        self._floating_bar = FloatingBar()
        self._audio_player = AudioPlayer()
        self._transcriber = Transcriber(
            language=self._settings.language,
            model_size=self._settings.model_size,
        )
        self._transcript_popup = TranscriptPopup()
        self._typer = Typer()

        self._on_recording_start: Callable[[], None] = self._handle_recording_start
        self._on_recording_stop: Callable[[], None] = self._handle_recording_stop

        self._hotkey: GlobalHotkey = GlobalHotkey(
            hotkey_str="<ctrl_l>",
            on_activate=self._on_recording_start,
            on_deactivate=self._on_recording_stop,
        )

    # -- Properties ------------------------------------------------------

    @property
    def settings(self) -> Settings:
        """Application settings (read/write)."""
        return self._settings

    @property
    def hotkey(self) -> GlobalHotkey:
        """Global hotkey listener instance."""
        return self._hotkey

    @property
    def running(self) -> bool:
        """Whether the background service is active."""
        return self._running

    # -- Lifecycle -------------------------------------------------------

    def start(self) -> None:
        """Start the background service: load settings, start global hotkey listener."""
        if self._running:
            return
        self._running = True
        self._hotkey.start()

    def stop(self) -> None:
        """Gracefully stop the background service."""
        self._running = False
        self._hotkey.stop()

    # -- Hotkey management -----------------------------------------------

    def update_hotkey(self, new_hotkey_str: str) -> None:
        """Change the hotkey binding in settings and in the running listener."""
        self._settings.hotkey = new_hotkey_str
        self._hotkey.update_hotkey(new_hotkey_str)

    # -- Recording handlers ----------------------------------------------

    def _handle_recording_start(self) -> None:
        """Start the recorder and show the floating bar."""
        print("[BG] recording start callback", flush=True)
        try:
            self._recorder.start()
        except Exception as exc:
            print("[BG] recorder start failed:", repr(exc), flush=True)
            self._floating_bar.show("Audio unavailable")
            return
        self._floating_bar.show(*_BAR_RECORDING)

    def _handle_recording_stop(self) -> None:
        """Stop recording, transcribe, type text, and update the floating bar."""
        print("[BG] recording stop callback", flush=True)
        self._floating_bar.show(*_BAR_LOADING)
        try:
            path = self._recorder.stop()
        except Exception as exc:
            print("[BG] recorder stop failed:", repr(exc), flush=True)
            self._floating_bar.show(*_BAR_ERROR)
            return
        self._audio_player.show(path)

        try:
            self._transcriber.update_language("en")
            self._transcriber.update_model_size("tiny")
            text = self._transcriber.transcribe(path)
            self._transcript_popup.show(text)
            if not self._typer.type_text(text):
                self._floating_bar.show(*_BAR_ERROR)
                return
            self._floating_bar.hide()
        except Exception as exc:
            print("[BG] transcription failed:", repr(exc), flush=True)
            self._floating_bar.show(*_BAR_ERROR)

    # -- Recording callbacks (kept for backward compatibility) -----------

    def set_recording_callbacks(
        self,
        on_start: Callable[[], None],
        on_stop: Callable[[], None],
    ) -> None:
        """Connect custom start/stop callbacks to the hotkey listener."""
        self._on_recording_start = on_start
        self._on_recording_stop = on_stop
        self._hotkey = GlobalHotkey(
            hotkey_str=self._settings.hotkey,
            on_activate=self._on_recording_start,
            on_deactivate=self._on_recording_stop,
        )
        # Restart listener with new callbacks if already running
        if self._running:
            self._hotkey.start()

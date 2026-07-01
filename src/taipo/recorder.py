"""Recorder — captures raw audio at 16 kHz mono.

Uses sounddevice. Buffers chunks so the full clip can be saved after
recording and played back for verification.

Note: sounddevice is imported lazily inside methods to avoid failing at
module load time when the PortAudio runtime library is missing.
"""
from __future__ import annotations

import tempfile
import wave
from pathlib import Path
from typing import TYPE_CHECKING, Callable

if TYPE_CHECKING:
    import numpy as np
    import sounddevice as sd  # type: ignore[import-untyped]


class RecordingError(Exception):
    """Raised when recording cannot start or stop."""


class Recorder:
    """Audio capture component."""

    SAMPLE_RATE: int = 16000
    CHANNELS: int = 1
    DTYPE: str = "int16"

    def __init__(self, *, device: int | None = None) -> None:
        self._device = device
        self._stream: sd.InputStream | None = None
        self._chunks: list[np.ndarray] = []
        self._recording_path: Path | None = None
        self._on_chunk: Callable[[np.ndarray], None] | None = None

    @property
    def device(self) -> int | None:
        """Input device index (or None for default)."""
        return self._device

    @device.setter
    def device(self, value: int | None) -> None:
        self._device = value

    def set_chunk_callback(self, callback: Callable[[np.ndarray], None]) -> None:
        """Register a callback that receives raw audio chunks while recording."""
        self._on_chunk = callback

    def start(self) -> None:
        """Begin capturing audio from the selected input device."""
        if self._stream is not None:
            raise RecordingError("Recorder is already running")
        import numpy as np  # noqa: PLC0415

        try:
            import sounddevice as sd  # noqa: PLC0415
        except OSError as exc:
            raise RecordingError("Audio input is unavailable") from exc

        self._chunks = []
        self._recording_path = None
        self._stream = sd.InputStream(
            samplerate=self.SAMPLE_RATE,
            channels=self.CHANNELS,
            dtype=self.DTYPE,
            device=self._device,
            callback=self._on_data,
        )
        self._stream.start()

    def _on_data(
        self, indata: np.ndarray, frames: int, time, status: sd.CallbackFlags
    ) -> None:
        """PortAudio callback — runs in a separate thread."""
        if status:
            # In production we would log this.
            return
        chunk = indata.copy()
        self._chunks.append(chunk)
        if self._on_chunk is not None:
            self._on_chunk(chunk)

    def stop(self) -> Path:
        """Stop recording, save to a WAV file, and return the file path."""
        if self._stream is None:
            raise RecordingError("Recorder is not running")
        import numpy as np  # noqa: PLC0415
        import sounddevice as sd  # noqa: PLC0415

        self._stream.stop()
        self._stream.close()
        self._stream = None

        if not self._chunks:
            raise RecordingError("No audio was captured")

        audio = np.concatenate(self._chunks, axis=0)
        self._chunks = []

        path = self._save_wav(audio)
        self._recording_path = path
        return path

    @property
    def last_recording_path(self) -> Path | None:
        """Path to the most recent saved WAV file, if any."""
        return self._recording_path

    def _save_wav(self, audio: np.ndarray) -> Path:
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
        path = Path(tmp.name)
        tmp.close()
        with wave.open(str(path), "wb") as wf:
            wf.setnchannels(self.CHANNELS)
            wf.setsampwidth(2)  # int16 = 2 bytes
            wf.setframerate(self.SAMPLE_RATE)
            wf.writeframes(audio.tobytes())
        return path

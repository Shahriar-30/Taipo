"""Transcriber — runs Faster-Whisper locally.

Receives audio chunks or file paths, returns final transcript.
Uses English-only transcription with the fastest available default model.
"""

from __future__ import annotations

import pathlib
from typing import TYPE_CHECKING, Any


class TranscriptionError(Exception):
    """Raised when Faster-Whisper cannot produce a transcript."""


class Transcriber:
    """Faster-Whisper-based speech-to-text component."""

    def __init__(self, *, language: str = "en", model_size: str = "tiny") -> None:
        self._language = self._normalize_language(language)
        self._model_size = model_size or "tiny"
        self._model: Any | None = None

    def update_language(self, language: str) -> None:
        """Update the language used for future transcriptions."""
        normalized_language = self._normalize_language(language)
        if self._language != normalized_language:
            self._language = normalized_language

    def update_model_size(self, model_size: str) -> None:
        """Keep transcription on the fastest English model."""
        target_size = "tiny"
        if self._model_size != target_size or model_size != target_size:
            self._model_size = target_size
            self._model = None

    def transcribe(self, audio_path: str | pathlib.Path) -> str:
        """Transcribe an audio file and return the final transcript text.

        The model is loaded lazily on the first call.
        """
        if self._model is None:
            self._load_model()

        segments, _info = self._model.transcribe(
            str(audio_path),
            language=self._language,
            task="transcribe",
            initial_prompt=None,
        )
        return " ".join(segment.text for segment in segments).strip()

    def _load_model(self) -> None:
        """Load the Faster-Whisper model (CPU + int8 by default)."""
        try:
            from faster_whisper import WhisperModel  # noqa: PLC0415
        except ImportError as exc:
            raise TranscriptionError(
                "faster-whisper is not installed"
            ) from exc

        model_size = self._model_size or "tiny"
        self._model = WhisperModel(
            model_size,
            device="cpu",
            compute_type="int8",
        )

    @staticmethod
    def _normalize_language(language: str) -> str:
        """Normalize user-facing language names to Whisper language codes."""
        normalized = (language or "").strip().lower()
        if normalized in {"english", "en", "eng"}:
            return "en"
        return "en"

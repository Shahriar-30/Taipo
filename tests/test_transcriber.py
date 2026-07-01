"""Tests for Transcriber — Faster-Whisper local STT."""

import builtins
import sys
from pathlib import Path
from unittest.mock import MagicMock

# Mock faster-whisper before importing the module under test because it
# is not installed in this environment.
mock_fw = MagicMock()
sys.modules["faster_whisper"] = mock_fw

import pytest  # noqa: E402

from taipo.transcriber import Transcriber, TranscriptionError  # noqa: E402


def test_transcribe_returns_joined_text() -> None:
    transcriber = Transcriber(language="en", model_size="tiny")
    mock_segment = MagicMock()
    mock_segment.text = "Hello world"
    mock_model = MagicMock()
    mock_model.transcribe.return_value = ([mock_segment], MagicMock())
    mock_fw.WhisperModel.return_value = mock_model

    text = transcriber.transcribe(Path("/tmp/fake.wav"))

    assert text == "Hello world"
    mock_fw.WhisperModel.assert_called_once_with(
        "tiny", device="cpu", compute_type="int8"
    )
    mock_model.transcribe.assert_called_once_with(
        str(Path("/tmp/fake.wav")),
        language="en",
        task="transcribe",
        initial_prompt=None,
    )


def test_transcribe_loads_model_once() -> None:
    mock_fw.reset_mock()
    transcriber = Transcriber(language="en", model_size="base")
    mock_segment = MagicMock()
    mock_segment.text = "Test"
    mock_model = MagicMock()
    mock_model.transcribe.return_value = ([mock_segment], MagicMock())
    mock_fw.WhisperModel.return_value = mock_model

    transcriber.transcribe(Path("/tmp/a.wav"))
    transcriber.transcribe(Path("/tmp/b.wav"))

    mock_fw.WhisperModel.assert_called_once()
    assert mock_model.transcribe.call_count == 2


def test_transcribe_surfaces_missing_dependency(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    transcriber = Transcriber(language="en")

    real_import = builtins.__import__

    def _raise_for_faster_whisper(name: str, *args: object, **kwargs: object) -> object:
        if name == "faster_whisper" or name.startswith("faster_whisper."):
            raise ImportError("faster-whisper is not installed")
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", _raise_for_faster_whisper)
    with pytest.raises(TranscriptionError, match="not installed"):
        transcriber.transcribe(Path("/tmp/fake.wav"))


def test_update_language_forces_english() -> None:
    transcriber = Transcriber(language="en", model_size="tiny")
    mock_segment = MagicMock()
    mock_segment.text = "Hello"
    mock_model = MagicMock()
    mock_model.transcribe.return_value = ([mock_segment], MagicMock())
    mock_fw.WhisperModel.return_value = mock_model

    transcriber.update_language("bn")
    text = transcriber.transcribe(Path("/tmp/fake.wav"))

    assert text == "Hello"
    mock_model.transcribe.assert_called_once_with(
        str(Path("/tmp/fake.wav")),
        language="en",
        task="transcribe",
        initial_prompt=None,
    )


def test_update_model_size_forces_reload() -> None:
    transcriber = Transcriber(language="en", model_size="tiny")
    mock_segment = MagicMock()
    mock_segment.text = "Hello"
    mock_model = MagicMock()
    mock_model.transcribe.return_value = ([mock_segment], MagicMock())
    mock_fw.WhisperModel.return_value = mock_model

    transcriber.transcribe(Path("/tmp/fake.wav"))
    mock_fw.WhisperModel.assert_called_with("tiny", device="cpu", compute_type="int8")

    mock_fw.reset_mock()
    transcriber.update_model_size("small")
    transcriber.transcribe(Path("/tmp/fake.wav"))
    mock_fw.WhisperModel.assert_called_with("tiny", device="cpu", compute_type="int8")


def test_update_language_idempotent() -> None:
    transcriber = Transcriber(language="en", model_size="tiny")
    mock_segment = MagicMock()
    mock_segment.text = "Hello"
    mock_model = MagicMock()
    mock_model.transcribe.return_value = ([mock_segment], MagicMock())
    mock_fw.WhisperModel.return_value = mock_model

    transcriber.update_language("en")
    text1 = transcriber.transcribe(Path("/tmp/a.wav"))
    text2 = transcriber.transcribe(Path("/tmp/b.wav"))

    assert text1 == "Hello"
    assert text2 == "Hello"
    assert mock_model.transcribe.call_args_list[0].args[0] == str(Path("/tmp/a.wav"))
    assert mock_model.transcribe.call_args_list[0].kwargs["language"] == "en"
    assert mock_model.transcribe.call_count == 2


def test_transcribe_normalizes_any_language_to_english() -> None:
    transcriber = Transcriber(language="Bangla", model_size="tiny")
    mock_segment = MagicMock()
    mock_segment.text = "Hello"
    mock_model = MagicMock()
    mock_model.transcribe.return_value = ([mock_segment], MagicMock())
    mock_fw.WhisperModel.return_value = mock_model

    transcriber.transcribe(Path("/tmp/fake.wav"))

    assert mock_model.transcribe.call_args.kwargs["language"] == "en"
    assert mock_model.transcribe.call_args.kwargs["task"] == "transcribe"
    assert mock_model.transcribe.call_args.kwargs["initial_prompt"] is None

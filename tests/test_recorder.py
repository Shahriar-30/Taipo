"""Tests for Recorder — audio capture at 16 kHz mono."""

import builtins
import os
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

# Mock sounddevice before importing the module under test because PortAudio
# is not available in this environment.
mock_sd = MagicMock()
sys.modules["sounddevice"] = mock_sd

import numpy as np  # noqa: E402
import pytest  # noqa: E402

from taipo.recorder import Recorder, RecordingError  # noqa: E402


def test_recorder_requires_stream_to_start() -> None:
    r = Recorder()
    r.start()
    with pytest.raises(RecordingError, match="already running"):
        r.start()


def test_recorder_stop_without_start() -> None:
    r = Recorder()
    with pytest.raises(RecordingError, match="not running"):
        r.stop()


def test_recorder_save_wav() -> None:
    fake_audio = np.zeros((1600, 1), dtype=np.int16)
    r = Recorder()
    with patch("sounddevice.InputStream") as mock_stream_cls:
        mock_stream = MagicMock()
        mock_stream_cls.return_value = mock_stream
        r.start()
        r._on_data(fake_audio, 1600, None, None)
        path = r.stop()
        assert path.exists()
        assert path.suffix == ".wav"
        os.remove(path)


def test_recorder_surfaces_audio_backend_error(monkeypatch) -> None:
    original_import = builtins.__import__

    def fail_import(name, *args, **kwargs):
        if name == "sounddevice":
            raise OSError("PortAudio library not found")
        return original_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", fail_import)

    with pytest.raises(RecordingError, match="Audio input is unavailable"):
        Recorder().start()

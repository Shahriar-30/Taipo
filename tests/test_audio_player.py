"""Tests for AudioPlayer UI suppression."""

import tkinter as tk
from pathlib import Path

import taipo.audio_player as audio_player_module
from taipo.audio_player import AudioPlayer


class DummyWindow:
    def __init__(self, *args, **kwargs) -> None:
        self.kwargs = kwargs

    def destroy(self) -> None:
        self.destroyed = True

    def update_idletasks(self) -> None:
        pass

    def winfo_exists(self) -> bool:
        return False

    def title(self, value: str) -> None:
        self.title_value = value

    def resizable(self, *args, **kwargs) -> None:
        pass

    def geometry(self, value: str) -> None:
        self.geometry_value = value


class DummyTk(DummyWindow):
    def withdraw(self) -> None:
        pass

    def after(self, *args, **kwargs) -> None:
        callback = args[1]
        callback()


def test_audio_player_show_is_disabled(monkeypatch) -> None:
    monkeypatch.setattr(tk, "_default_root", None)
    monkeypatch.setattr(tk, "Tk", lambda: DummyTk())
    monkeypatch.setattr(tk, "Toplevel", lambda *_args, **_kwargs: DummyWindow())

    player = AudioPlayer()
    player.show(Path("/tmp/fake.wav"))

    assert player._window is None

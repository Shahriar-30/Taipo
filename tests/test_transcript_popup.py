"""Tests for TranscriptPopup — verifies Tkinter window creation."""

import tkinter as tk

import pytest

import taipo.transcript_popup as transcript_popup_module
from taipo.transcript_popup import TranscriptPopup  # noqa: E402


class DummyWidget:
    def __init__(self, *args, **kwargs) -> None:
        self.kwargs = kwargs

    def config(self, **kwargs) -> None:
        self.kwargs.update(kwargs)

    def pack(self, *args, **kwargs) -> None:
        pass

    def grid(self, *args, **kwargs) -> None:
        pass

    def destroy(self) -> None:
        self.destroyed = True

    def insert(self, *args, **kwargs) -> None:
        pass


class DummyWindow(DummyWidget):
    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.attributes_calls: list[tuple[str, object]] = []
        self.after_calls: list[tuple[int, object]] = []

    def attributes(self, name: str, value: object = None) -> None:
        self.attributes_calls.append((name, value))

    def title(self, value: str) -> None:
        self.title_value = value

    def resizable(self, *args, **kwargs) -> None:
        pass

    def winfo_exists(self) -> bool:
        return True

    def update_idletasks(self) -> None:
        pass

    def winfo_reqwidth(self) -> int:
        return 300

    def winfo_reqheight(self) -> int:
        return 200

    def winfo_screenwidth(self) -> int:
        return 1920

    def winfo_screenheight(self) -> int:
        return 1080

    def geometry(self, value: str) -> None:
        self.geometry_value = value


class DummyTk(DummyWindow):
    def withdraw(self) -> None:
        pass


def test_transcript_popup_initializes(monkeypatch: pytest.MonkeyPatch) -> None:
    root = DummyTk()
    window = DummyWindow()

    monkeypatch.setattr(tk, "_default_root", None)
    monkeypatch.setattr(tk, "Tk", lambda: DummyTk())
    monkeypatch.setattr(tk, "Toplevel", lambda *_args, **_kwargs: window)
    monkeypatch.setattr(tk, "Text", DummyWidget)
    monkeypatch.setattr(tk, "Button", DummyWidget)
    monkeypatch.setattr(tk, "DISABLED", "disabled")

    popup = TranscriptPopup()
    assert popup._window is None

    popup.show("hello world")

    assert popup._window is None


def test_transcript_popup_close(monkeypatch: pytest.MonkeyPatch) -> None:
    root = DummyTk()
    window = DummyWindow()

    monkeypatch.setattr(tk, "_default_root", None)
    monkeypatch.setattr(tk, "Tk", lambda: DummyTk())
    monkeypatch.setattr(tk, "Toplevel", lambda *_args, **_kwargs: window)
    monkeypatch.setattr(tk, "Text", DummyWidget)
    monkeypatch.setattr(tk, "Button", DummyWidget)
    monkeypatch.setattr(tk, "DISABLED", "disabled")

    popup = TranscriptPopup()
    popup.show("hi")
    assert popup._window is None
    popup.close()
    assert popup._window is None

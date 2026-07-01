import tkinter as tk

import pytest

import taipo.floating_bar as floating_bar_module
from taipo.floating_bar import FloatingBar


class DummyWidget:
    def __init__(self, *args, **kwargs) -> None:
        self.kwargs = kwargs

    def config(self, **kwargs) -> None:
        self.kwargs.update(kwargs)

    def pack(self, *args, **kwargs) -> None:
        return None

    def grid(self, *args, **kwargs) -> None:
        return None

    def withdraw(self) -> None:
        return None

    def deiconify(self) -> None:
        return None

    def update_idletasks(self) -> None:
        return None

    def winfo_reqwidth(self) -> int:
        return 120

    def winfo_reqheight(self) -> int:
        return 40

    def winfo_screenwidth(self) -> int:
        return 1920

    def winfo_screenheight(self) -> int:
        return 1080


class DummyWindow(DummyWidget):
    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.attributes_calls: list[tuple[str, object]] = []
        self.after_calls: list[tuple[int, object]] = []

    def attributes(self, name: str, value: object = None) -> None:
        self.attributes_calls.append((name, value))
        if name == "-disabled":
            raise tk.TclError("bad attribute")

    def overrideredirect(self, value: bool) -> None:
        self.overrideredirect_value = value

    def geometry(self, value: str) -> None:
        self.geometry_value = value

    def after(self, ms: int, *args, **kwargs) -> None:
        self.after_calls.append((ms, args, kwargs))


def test_floating_bar_initializes_without_disabled_attribute(monkeypatch) -> None:
    root = DummyWindow()
    window = DummyWindow()

    class DummyTk(DummyWindow):
        pass

    monkeypatch.setattr(tk, "_default_root", None)
    monkeypatch.setattr(tk, "Tk", lambda: DummyTk())
    monkeypatch.setattr(tk, "Toplevel", lambda *_args, **_kwargs: window)
    monkeypatch.setattr(tk, "Frame", DummyWidget)
    monkeypatch.setattr(tk, "Label", DummyWidget)

    bar = FloatingBar()

    assert bar._window is window
    assert ("-topmost", True) in window.attributes_calls
    assert any(name == "-disabled" for name, _ in window.attributes_calls)


def test_floating_bar_schedules_show_hide_regardless_of_thread() -> None:
    window = DummyWindow()
    root = DummyWindow()
    bar = FloatingBar.__new__(FloatingBar)
    bar._root = root
    bar._window = window
    bar._content = DummyWidget()
    bar._label = DummyWidget()

    bar.show("Recording...")
    bar.hide()

    assert len(root.after_calls) == 2
    assert bar._content.kwargs == {}
    assert bar._label.kwargs == {}

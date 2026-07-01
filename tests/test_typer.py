"""Tests for direct text injection."""

import importlib
import os
import sys
import types
from unittest.mock import MagicMock

import pytest


def test_typer_uses_keyboard_controller(monkeypatch: pytest.MonkeyPatch) -> None:
    """The typer should send transcribed text to the active cursor via pynput."""
    controller_instance = MagicMock()
    controller_cls = MagicMock(return_value=controller_instance)

    keyboard_module = types.SimpleNamespace(Controller=controller_cls)
    pynput_module = types.SimpleNamespace(keyboard=keyboard_module)

    # Mock platform detection so the test runs regardless of display server
    platform_utils_module = types.SimpleNamespace(is_wayland=lambda: False)
    monkeypatch.setitem(sys.modules, "taipo.platform_utils", platform_utils_module)
    monkeypatch.setitem(sys.modules, "pynput", pynput_module)
    monkeypatch.setitem(sys.modules, "pynput.keyboard", keyboard_module)
    sys.modules.pop("taipo.typer", None)

    typer_module = importlib.import_module("taipo.typer")
    typer = typer_module.Typer()

    typer.type_text("hello world")

    controller_cls.assert_called_once_with()
    controller_instance.type.assert_called_once_with("hello world")


def test_resolve_ydotool_socket_prefers_env(
    monkeypatch: pytest.MonkeyPatch, tmp_path: os.PathLike[str]
) -> None:
    """Socket resolution should honor YDOTOOL_SOCKET when it exists."""
    socket_path = tmp_path / "ydotool.sock"
    socket_path.touch()
    monkeypatch.setenv("YDOTOOL_SOCKET", str(socket_path))

    typer_module = importlib.import_module("taipo.typer")
    assert typer_module.resolve_ydotool_socket() == str(socket_path)


def test_type_via_ydotool_skips_without_daemon(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Do not shell out to ydotool when ydotoold is unavailable."""
    typer_module = importlib.import_module("taipo.typer")
    monkeypatch.setattr(typer_module, "_SETUP_WARNED", False)
    monkeypatch.setattr(typer_module, "_ENSURE_ATTEMPTED", True)
    monkeypatch.setattr(typer_module, "resolve_ydotool_socket", lambda: None)
    monkeypatch.setattr(typer_module, "socket_permission_issue", lambda: None)
    monkeypatch.setattr(typer_module.shutil, "which", lambda name: "/usr/bin/ydotool")

    typer_module.Typer._type_via_ydotool("hello")

    captured = capsys.readouterr()
    assert "ydotoold" in captured.out
    assert "terminate called" not in captured.err


def test_ensure_ydotoold_returns_true_when_socket_exists(
    monkeypatch: pytest.MonkeyPatch, tmp_path: os.PathLike[str]
) -> None:
    """ensure_ydotoold should not shell out when a writable socket already exists."""
    typer_module = importlib.import_module("taipo.typer")
    socket_path = tmp_path / "ydotool.sock"
    socket_path.touch()
    monkeypatch.setattr(typer_module, "_ENSURE_ATTEMPTED", False)
    monkeypatch.setenv("YDOTOOL_SOCKET", str(socket_path))

    pkexec = MagicMock()
    monkeypatch.setattr(typer_module.subprocess, "run", pkexec)

    assert typer_module.ensure_ydotoold() is True
    pkexec.assert_not_called()
    assert os.environ["YDOTOOL_SOCKET"] == str(socket_path)


def test_ensure_ydotoold_starts_daemon_via_pkexec(
    monkeypatch: pytest.MonkeyPatch, tmp_path: os.PathLike[str]
) -> None:
    """ensure_ydotoold should invoke pkexec once when no socket is available."""
    typer_module = importlib.import_module("taipo.typer")
    socket_path = tmp_path / "ydotool.sock"
    monkeypatch.setattr(typer_module, "_ENSURE_ATTEMPTED", False)
    monkeypatch.setenv("YDOTOOL_SOCKET", str(socket_path))
    monkeypatch.setattr(typer_module.time, "sleep", lambda _: None)
    monkeypatch.setattr(
        typer_module.shutil,
        "which",
        lambda name: "/usr/bin/ydotoold" if name == "ydotoold" else "/usr/bin/pkexec",
    )

    calls: list[list[str]] = []

    def fake_run(cmd: list[str], **kwargs: object) -> MagicMock:
        calls.append(cmd)
        if cmd[0] == "pkexec":
            socket_path.touch()
        return MagicMock(returncode=0)

    monkeypatch.setattr(typer_module.subprocess, "run", fake_run)

    assert typer_module.ensure_ydotoold() is True
    assert calls[0][0] == "pkexec"
    assert typer_module._ENSURE_ATTEMPTED is True

# Project Overview

Name: Taipo

Purpose:
Cross-platform voice typing application. Hold a hotkey, speak, and the
transcribed text is typed directly into whatever app currently has focus —
no copy-paste, no switching windows.

## V1 Flow

Hold hotkey -> Record -> Faster-Whisper -> Type text into focused app.

## Goals

- Offline first — no cloud STT dependency, works with no internet connection
- Fast — minimal latency between releasing the hotkey and text appearing
- Beautiful Neubrutalism UI (see design.md)
- Windows/Linux/macOS support
- **Pure Python** — entire stack (UI, hotkey capture, audio, STT, text injection) runs on Python, no Node/Electron/Tauri runtime

## Tech stack (Python-only)

- UI (Dashboard + Settings): Tkinter, or `customtkinter` if Neubrutalism styling needs more control over widget appearance than stock Tkinter allows
- Global hotkey: `pynput` (cross-platform keyboard listener) or `keyboard` library
- Audio recording: `sounddevice` or `pyaudio`
- STT: `faster-whisper`
- Text injection (Typer): `pynput.keyboard.Controller` for cross-platform typing simulation
  - Note: Wayland (Linux) may need `ydotool` shelled out via subprocess, since `pynput` has limited Wayland support — flag as a platform-specific exception
- Settings storage: SQLite (`sqlite3`, stdlib) per decisions.md
- Tray icon / background presence: `pystray`
- Packaging: `PyInstaller` or `Nuitka` for distributing as a single executable per OS

## Platform-specific risk areas

- **Text injection on Wayland**: most fragile point — `pynput` works reliably on X11/Windows/macOS but Wayland restricts synthetic input for security reasons. Likely needs `ydotool` or `wtype` as a fallback, with a setup step asking the user to install it.
- **Global hotkey on macOS**: requires Accessibility permissions — app must prompt for this on first run.
- **Background Service persistence**: since there's no Electron/Tauri main process, "always running" means either a `pystray`-based tray app kept alive in a loop, or a proper OS service/daemon registration per platform.

## Non-goals (for now)

- AI assistant / cleanup pass (postponed per decisions.md)
- Cloud STT fallback
- Mobile support

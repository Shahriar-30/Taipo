# Roadmap

## V0.1 — Voice typing

- Global hotkey (hold-to-talk) wired up via `pynput`/`keyboard`
- Recorder captures audio (`sounddevice`/`pyaudio`) at 16kHz mono
- Faster-Whisper transcription (English only, single fixed model size)
- Direct inject via `pynput.keyboard.Controller`
- Floating bar (bottom-center, frameless, non-focusable) shows during recording/transcribing
- Goal: prove the core loop end-to-end — hold key, speak, text appears

## V0.2 — Settings & control center

- Dashboard window (Tkinter), opened from tray icon (`pystray`)
- Settings stored in JSON: hotkey binding, mic device, model size
- Mic device selector, model size selector in Dashboard
- Background Service runs independently of Dashboard being open/closed
- Note: transcript history postponed (per your direct-inject-only, no-history decision) — revisit only if a real need shows up

## V0.3 — Multi-language

- Language dropdown in Dashboard: English, Bangla
- Selected language (`en`/`bn`) passed to Faster-Whisper, stored in Settings
- Benchmark Bangla accuracy across model sizes (tiny/base/small) before picking a default — flagged risk from architecture.md
- Wayland text-injection fallback (`ydotool`/`wtype`) implemented and tested, if not already covered in V0.1

## V1.0 — Stable release

- Neubrutalism UI applied across Dashboard + floating bar (per design.md)
- Packaged as a single executable per OS (`PyInstaller`/`Nuitka`)
- macOS Accessibility permission prompt on first run
- Cross-platform testing pass: Windows, Linux (X11 + Wayland), macOS
- Settings migration path to SQLite evaluated (per decisions.md) — only executed if needed, not required for V1.0
- Bug-fix/polish pass, no new features

## Explicitly out of scope (until further notice)

- AI cleanup/assistant pass (postponed per decisions.md)
- Auto language detection (manual dropdown only)
- Cloud STT fallback
- Mobile support

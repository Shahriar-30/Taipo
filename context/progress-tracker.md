# Progress

## Current Milestone

V0.1 — Voice typing (core loop)

## Completed

- [x] Documentation initialized (project context files written)
- [x] Project structure initialized (package layout, `pyproject.toml`, entry point, Hello World program)
- [x] Implement basic Tkinter control center (Dashboard skeleton)
- [x] Dashboard redesigned with colorful Neubrutalism style
  - Dark teal sidebar (logo, tagline, status indicator)
  - Warm cream background with gold accent divider
  - Coral primary buttons, gold secondary buttons
  - Teal success/active indicators, ocean-blue info badges
  - 6px offset hard shadows, 3px navy borders
- [x] Wire up global hotkey (hold-to-talk) via `pynput`
  - `src/taipo/global_hotkey.py` — full `GlobalHotkey` class with `pynput.keyboard.Listener`
  - Hold-to-talk: keydown → `on_activate()`, keImplement Transcriber (Faster-Whisper, English only, fixed model)yup → `on_deactivate()`
  - Configurable via Settings; runtime hotkey change without listener restart
  - Dashboard "Change" button opens Neubrutalism modal: press any key → Save → persists to JSON
  - Dashboard "Save Settings" persists language selection
  - `src/taipo/settings.py` — full JSON read/write with defaults, hotkey display names
  - `src/taipo/background_service.py` — owns Settings + GlobalHotkey lifecycle
  - `src/taipo/main.py` — launches BackgroundService then Dashboard
- [x] Fix Wayland hotkey listener blocking mouse/keyboard on startup
  - Removed exclusive `evdev` device grab; read keyboard events passively instead
  - Filter input devices to keyboards only (exclude mice/touchpads)

## Current Focus (from `feature-specs/09-bangla-translation.md`)

- [x] Fix floating bar not showing up during recording
- [x] Implement Bangla transcription support
  - Language dropdown (English / Bangla) already in Dashboard
  - Transcriber now passes the selected language through to Faster-Whisper
  - When language is `bn`, transcribe with Faster-Whisper in Bangla

> **Scope note:** Multi-language (English + Bangla) is defined in V0.3 in `roadmap.md`, but `feature-specs/09-bangla-translation.md` requests it during V0.1. Proceeding as requested but flagging the milestone conflict.

## Next

- [ ] Implement Typer (direct inject via `pynput.keyboard.Controller`)
- [ ] End-to-end test: hold key → speak → text appears in focused app

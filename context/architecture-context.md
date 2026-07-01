# Architecture

## Components

### Dashboard (Control Center)

- Tkinter window — opened from tray icon (`pystray`), never required for normal dictation flow
- Shows: usage stats, model selection, microphone selection
- **Language dropdown** — two options: English, Bangla. Selected value passed to Faster-Whisper as the `language` param (`en` / `bn`). Auto-detection postponed — see Open questions.
- Read/write access to Settings only — no direct access to Recorder/Transcriber
- Communicates with Background Service via a simple in-process queue or shared state object (single Python process, no IPC needed across separate executables)

### Background Service

- Always-running loop, kept alive via `pystray` tray icon (acts as the "main process" since there's no Tauri/Electron shell)
- Owns the lifecycle of: Global Hotkey listener, Recorder, Transcriber, Typer
- Runs regardless of whether Dashboard window is open or closed
- Single source of truth for current state (idle / recording / transcribing / typing)
- Dashboard subscribes to state changes via callback or polling, since everything lives in one Python process

### Global Hotkey

- Captured via `pynput` (cross-platform) or `keyboard` library
- Push-to-talk model: keydown → start Recorder, keyup → stop Recorder + trigger Transcriber
- Must work regardless of which app currently has focus
- Configurable key combo, stored in Settings
- macOS: requires Accessibility permission, must prompt on first run

### Recorder

- Captures raw audio via `sounddevice` or `pyaudio` at 16kHz mono (Faster-Whisper's expected input)
- Streams audio chunks to Transcriber rather than buffering the full clip, to minimize latency
- Triggers the floating bar to appear the moment recording starts

### Transcriber (Faster-Whisper)

- Runs Faster-Whisper locally — no cloud dependency, satisfies "offline first" goal
- Receives streamed audio chunks, returns final transcript
- Uses the language selected in Dashboard's dropdown (`en` or `bn`, passed through Settings) — no auto-detection in V1
- Model size (tiny/base/small/medium) configurable based on user's hardware — note: Bangla accuracy may need `small` or larger, since `tiny`/`base` are noticeably weaker on non-English languages

### Typer

- **Direct inject** — final transcript is typed immediately into whichever app currently has OS focus, via `pynput.keyboard.Controller`. No review-before-insert step in V1.
- Platform-specific exception: Wayland (Linux) restricts synthetic input — fallback to `ydotool`/`wtype` via subprocess, with a setup prompt if not installed
- Must NOT change focus, click, or otherwise interfere with the target app

### Settings (JSON for V1)

- Stores: hotkey binding, mic device, Whisper model size, selected language
- Flat JSON file, human-readable, easy to hand-edit during development
- Planned upgrade to SQLite later if needs grow (per decisions.md) — JSON is the source of truth for now
- Read by Dashboard for display, read by Background Service for runtime config

## Folder Structure

```
taipo/
├── src/
│   └── taipo/               # Main package
│       ├── __init__.py       # Package metadata
│       ├── __main__.py       # python -m taipo entry point
│       ├── main.py           # Application entry point
│       ├── background_service.py  # Always-running loop (tray icon lifecycle)
│       ├── dashboard.py      # Tkinter control center window
│       ├── floating_bar.py   # Bottom-center overlay during recording
│       ├── global_hotkey.py  # Hold-to-talk capture via pynput
│       ├── recorder.py       # Raw audio capture (16kHz mono)
│       ├── transcriber.py    # Faster-Whisper local STT
│       ├── typer.py          # Direct text injection via pynput
│       ├── settings.py       # JSON settings storage (V1)
│       └── types.py          # Shared types/interfaces (prevents circular imports)
├── tests/
│   ├── __init__.py
│   └── test_main.py
├── scripts/                  # Helper scripts (setup, dev tooling)
├── context/                  # Project documentation
│   ├── project-overview.md
│   ├── architecture-context.md
│   ├── ui-context.md
│   ├── code-standards.md
│   ├── decisions.md
│   ├── roadmap.md
│   ├── current-issue.md
│   ├── progress-tracker.md
│   └── feature-specs/        # Feature specification documents
├── pyproject.toml
├── README.md
└── AGENTS.md
```

## Rules

- **Dashboard never steals typing focus.** Opening or interacting with the Dashboard window must never change which app receives keystrokes.
- **Floating bar appears bottom-center.** A minimal, always-on-top Tkinter `Toplevel` (borderless, `overrideredirect(True)`, non-focusable) shows during active recording/transcribing, positioned bottom-center of the screen, and disappears automatically when transcription completes.
- **Direct inject only.** No transcript review/edit step before typing — speed over caution in V1.

## Data flow

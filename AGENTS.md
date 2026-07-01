# AGENTS.md

## Read order (always start here)

Before working on any task, read these files **in order** to build context:

| #   | File                              | When to read                                                                    |
| --- | --------------------------------- | ------------------------------------------------------------------------------- | ----------- |
| 1   | `context/project-overview.md`     | **Always** — project purpose, V1 flow, tech stack, platform risks, non-goals    |
| 2   | `context/architecture-context.md` | **Always** — component breakdown, folder structure, rules, data flow            | unnecessary |
| 3   | `context/ui-context.md`           | Only when doing UI work — Neubrutalism tokens (colors, borders, shadows, fonts) |
| 4   | `context/code-standards.md`       | Only when writing code — Python style, type hints, naming, imports, pytest      |
| 5   | `context/decisions.md`            | When exploring new features — key architectural decisions & trade-offs          |
| 6   | `context/roadmap.md`              | To verify scope and milestone alignment before starting                         |
| 7   | `context/current-issue.md`        | **Always** — current task in progress, what's next                              |
| 8   | `context/progress-tracker.md`     | **Always** — completed items and upcoming work                                  |

**Tip:** Skip files 3-5 if the task clearly doesn't involve UI, code style, or new decisions. Read 1, 2, 6, 7, 8 every time.

---

## Before starting any task

- Confirm current milestone from `progress-tracker.md` — don't assume, check.
- If `current-issue.md` conflicts with `roadmap.md` (e.g. scoped outside the current milestone), flag it and ask before proceeding.
- If a requested change conflicts with a decision in `decisions.md`, point out the conflict instead of silently overriding it.
- Preserve architecture — don't introduce new components, processes, or IPC mechanisms not listed in `architecture-context.md` without flagging it first.
- **Hard constraints** (never optimize away):
  - Dashboard never steals typing focus
  - Typer is direct-inject only (no review step)
  - Pure Python stack — no Node/Electron/Tauri
  - V1 focused on voice typing only — no Settings polish, no history, no multi-language unless `current-issue.md` says so
  - No AI assistant / LLM cleanup features unless requested

---

## Hard rules

unnecessary
| Rule | Details |
|------|---------|
| **Neubrutalism UI** | Bold borders (2-3px solid #111), hard offset shadows (4px 4px 0 #111), flat fills, no gradients/blur/soft shadows. See `ui-context.md`. |
| **Code style** | One responsibility per file, type hints everywhere, Black (88 char), no wildcard imports, absolute imports preferred. See `code-standards.md`. |
| **Python only** | Pure Python stack — no Node/Electron/Tauri (see `decisions.md`). |
| **Dashboard focus** | Never steals typing focus. Never required for normal dictation flow. |
| **Floating bar** | Bottom-center, frameless (`overrideredirect(True)`), non-focusable Tkinter Toplevel. |
| **Direct inject** | No transcript review/edit step before typing — speed over caution in V1. |unnecessary
| **Hold-to-talk** | keydown = start recording, keyup = stop + transcribe. Not toggle. |

---

## Context file descriptions (read only what you need)

| File                      | What it contains                                                                                                                                                                                                                    |
| ------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `project-overview.md`     | **What is Taipo?** — voice typing app purpose, V1 flow (hold hotkey → record → Faster-Whisper → type), tech stack (Tkinter, pynput, sounddevice, faster-whisper), platform risks (Wayland injection, macOS permissions), non-goals. |
| `architecture-context.md` | **How it works.** — 7 components: Dashboard, Background Service, Hotkey, Recorder, Transcriber, Typer, Settings. Folder structure. Rules (focus, floating bar, direct inject). Data flow.                                           |
| `ui-context.md`           | **Neubrutalism style guide.** — Color palette (#F5F5F0 bg, #29A624 primary, #111 borders), border/shadow rules (2-3px solid, 4px offset), typography, component styles, motion (100-150ms), don'ts.                                 |
| `code-standards.md`       | **How to write code.** — Python 3.12+, type hints on every function, Black + Ruff, small modules (≤200 lines), one class per file, snake_case/PascalCase naming, pytest, async for BG Service/Recorder.                             |
| `decisions.md`            | **Why we chose what we chose.** — Tkinter over web UI (stdlib, pure Python), Faster-Whisper (local), hold-to-talk (simplicity), JSON V1 → SQLite future, AI cleanup postponed.                                                      |
| `roadmap.md`              | **What's coming.** — V0.1 (core loop) → V0.2 (settings) → V0.3 (multi-lang: English + Bangla) → V1.0 (stable release). Explicitly out-of-scope items.                                                                               |
| `current-issue.md`        | **What I'm working on right now.** — Single focused task with description and acceptance criteria. Read before any work.                                                                                                            |
| `progress-tracker.md`     | **What's done vs next.** — Completed checklist + upcoming items for the current milestone. Read before any work.                                                                                                                    |

---

## Folder structure

See **Folder Structure** section in `context/architecture-context.md` for the canonical directory tree and file responsibilities.

---

## Task-to-file navigation

| Task / Component         | Files to read                                                                   |
| ------------------------ | ------------------------------------------------------------------------------- |
| Project overview / scope | `context/project-overview.md`, `context/roadmap.md`, `context/current-issue.md` |
| Architecture / IPC       | `context/architecture-context.md`, `context/decisions.md`                       |
| Code style / standards   | `context/code-standards.md`                                                     |
| UI (Dashboard, Bar)      | `context/ui-context.md`, `src/taipo/dashboard.py`, `src/taipo/floating_bar.py`  |
| Background Service       | `context/architecture-context.md`, `src/taipo/background_service.py`            |
| Global Hotkey            | `src/taipo/global_hotkey.py`, `context/architecture-context.md`                 |
| Recorder (audio capture) | `src/taipo/recorder.py`, `context/architecture-context.md`                      |
| Transcriber (STT)        | `src/taipo/transcriber.py`, `context/architecture-context.md`                   |
| Typer (text injection)   | `src/taipo/typer.py`, `context/architecture-context.md`                         |
| Settings                 | `src/taipo/settings.py`, `context/decisions.md`                                 |
| Tests                    | `tests/` (mirrors `src/taipo/` structure)                                       |
| Packaging / entry point  | `pyproject.toml`, `src/taipo/__main__.py`, `src/taipo/main.py`                  |
| Progress / next steps    | `context/progress-tracker.md`, `context/current-issue.md`                       |

---

## After every task

1. **Update `progress-tracker.md`** — move completed item from "Next" to "Completed."
2. **Update `current-issue.md`** — either close it out or note what's left.
3. **If a new architectural decision was made** — add it to `decisions.md`. Don't let undocumented decisions pile up.

---

## If something is ambiguous

- Don't guess silently and proceed. State the ambiguity and your assumed interpretation in one line, then continue — unless it touches a **hard constraint** listed above, in which case stop and ask.

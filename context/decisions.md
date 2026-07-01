# Decisions

## UI: Tkinter

- Reasoning: ships with Python stdlib, zero extra runtime to bundle, fastest path to a working Dashboard/Settings window, keeps the whole stack pure Python (per project-overview.md)
- Trade-off accepted: less visually flexible than a web-based UI (Tauri/Electron) — Neubrutalism's bold borders/hard shadows are achievable but require manual `tk.Canvas` work or `customtkinter`, not free CSS
- Revisit if: Dashboard UI needs grow complex (rich history view, live waveform) and Tkinter styling becomes a real bottleneck

## STT: Faster-Whisper

- Reasoning: runs fully local (satisfies "offline first" goal), strong accuracy/speed trade-off, active community support
- Model size left configurable in Settings rather than hardcoded — lets users trade speed vs accuracy based on their hardware

## Hold-to-talk

- Reasoning: simplest mental model (press = recording, release = done), avoids needing a wake word or VAD (voice activity detection) to guess when speech starts/stops
- Trade-off accepted: requires holding a key for long dictation, vs toggle-to-talk which is hands-freer but riskier (forgetting to turn off)

## Bottom-center overlay

- Reasoning: visible but non-intrusive, doesn't block typical reading/working areas, consistent with where similar dictation tools place their indicator
- Must stay non-focusable and frameless per the architecture rule (Dashboard/overlay never steals typing focus)

## JSON settings initially

- Reasoning: zero setup, human-readable, easy to hand-edit during early development
- **Conflict to resolve**: architecture.md currently lists Settings as SQLite. Treat JSON as the literal V1/bootstrap choice — fastest to ship with — and SQLite as the planned upgrade once transcript history and multi-table needs (history log, model configs) outgrow a flat file
- Revisit when: transcript history is added (SQLite's querying beats scanning a JSON array) — at that point, migrate and update architecture.md to drop the ambiguity

## AI assistant postponed

- Reasoning: keeps V1 scope tight — local STT + typing is the core loop, an LLM cleanup/assistant pass adds latency, complexity, and a new dependency surface
- Revisit when: core dictation flow is stable and reliable; cleanup pass (punctuation, filler removal) was already flagged as a toggleable future step in architecture.md

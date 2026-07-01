# Current Issue

Completed: Rolled back to English-only transcription and pinned the transcriber to the fastest Faster-Whisper model.

- `src/taipo/transcriber.py` — English-only transcription with a lazy-loaded `tiny` model for low-latency speech-to-text
- `src/taipo/background_service.py` — recording flow now transcribes immediately after stop and shows the transcript popup
- `src/taipo/dashboard.py` — removed the language selection UI so the control center stays English-only
- `src/taipo/settings.py` — normalized settings to English and the `tiny` model
- Updated tests for the new English-only behavior

What's left:

- Implement Typer (direct inject via pynput)
- End-to-end test: hold key → speak → text appears in focused app

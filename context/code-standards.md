# Code Standards

## Language & tooling

- Python 3.12+
- Type hints on every function signature (params + return type) — no bare `def foo(x):`
- Black formatting, default line length (88)
- Ruff for linting (catches unused imports, undefined names, etc. — pairs well with Black)
- `mypy` in at least basic mode if the project grows past a few modules

## Structure

- Small modules — aim for under ~200 lines per file as a soft ceiling
- One responsibility per file (e.g. `recorder.py` only handles audio capture, not transcription)
- One class per file when the class is substantial; small related helper functions can share a file
- No circular imports — if two modules need each other, extract a shared interface/types module

## Naming

- snake_case for functions, variables, modules: `start_recording()`, `audio_buffer`
- PascalCase for classes: `class AudioRecorder:`
- UPPER_SNAKE_CASE for constants: `DEFAULT_SAMPLE_RATE = 16000`
- Private/internal helpers prefixed with `_`: `_validate_input()`
- Avoid abbreviations unless industry-standard (`cfg` is fine, `rcdr` is not)

## Functions

- Keep functions short — if it doesn't fit on one screen, it's doing too much
- Pure functions preferred where possible (no hidden side effects) — makes testing easier
- Avoid more than 3-4 positional params — use keyword-only args (`def foo(*, x, y)`) past that

## Error handling

- Catch specific exceptions, never bare `except:`
- Custom exception classes for domain errors (e.g. `class TranscriptionError(Exception):`)
- Fail loud in development, fail gracefully (logged + recoverable) in production

## Docstrings & comments

- Docstrings on public functions/classes (Google or NumPy style — pick one, stay consistent)
- Comments explain _why_, not _what_ — the code should already say what it does

## Imports

- Standard library → third-party → local, each group separated by a blank line
- No wildcard imports (`from module import *`)
- Absolute imports preferred over relative

## Testing

- pytest as the test runner
- Test file mirrors source file: `recorder.py` → `test_recorder.py`
- One test file per module, following the "one responsibility per file" rule above

## Async (where relevant)

- Use `async`/`await` consistently — don't mix sync blocking calls inside async functions without `run_in_executor` or similar
- Background Service and Recorder (streaming audio) are natural candidates for async

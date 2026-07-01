"""Tests for the entry point."""

from taipo.main import main


def test_main_imports() -> None:
    """Test that main is importable and callable (no-op, just verifies import)."""
    assert callable(main)


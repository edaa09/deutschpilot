"""Tests for the offline AI writing corrector.

Tests run with no API key configured, so they exercise the deterministic
offline path (no network calls).
"""

from __future__ import annotations

from flask import Flask

from app.ai import correct_writing


def test_empty_text_returns_zero(app: Flask) -> None:
    result = correct_writing("   ", level="A1")
    assert result.score == 0
    assert result.source == "offline"


def test_offline_correction_tidies_text(app: Flask) -> None:
    result = correct_writing("ich wohne in berlin", level="A1")
    assert result.source == "offline"
    # First letter capitalised and sentence-final punctuation added.
    assert result.corrected_text.startswith("Ich")
    assert result.corrected_text.endswith(".")
    assert 0 <= result.score <= 100
    assert result.feedback  # non-empty guidance


def test_offline_score_grows_with_length(app: Flask) -> None:
    short = correct_writing("Ich wohne hier.", level="A1")
    longer = correct_writing("Ich wohne hier. " * 20, level="A1")
    assert longer.score >= short.score

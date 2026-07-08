"""Tests for model helper properties."""

from __future__ import annotations

from flask import Flask

from app.models import QuizAttempt, QuizQuestion, Word, WordProgress


def test_word_display_includes_article(app: Flask) -> None:
    word = Word(german="Haus", english="house", article="das")
    assert word.display == "das Haus"


def test_word_display_without_article(app: Flask) -> None:
    word = Word(german="essen", english="to eat", article="")
    assert word.display == "essen"


def test_word_progress_accuracy(app: Flask) -> None:
    progress = WordProgress(times_reviewed=4, times_correct=3)
    assert progress.accuracy == 75.0


def test_word_progress_accuracy_no_reviews(app: Flask) -> None:
    assert WordProgress(times_reviewed=0, times_correct=0).accuracy == 0.0


def test_quiz_question_correct_answer(app: Flask) -> None:
    question = QuizQuestion(question="?", choices=["a", "b", "c"], correct_index=1)
    assert question.correct_answer == "b"


def test_quiz_attempt_percentage(app: Flask) -> None:
    assert QuizAttempt(score=3, total=4).percentage == 75
    assert QuizAttempt(score=0, total=0).percentage == 0

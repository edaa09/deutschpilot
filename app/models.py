"""Database models.

Everything the app stores lives here: vocabulary, grammar topics, quiz
questions, and the records used for progress tracking (quiz attempts, word
progress, and writing submissions).
"""

from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy import JSON, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.extensions import db

# Goethe / CEFR levels covered by version 1.
CEFR_LEVELS = ("A1", "A2", "B1", "B2")


def _now() -> datetime:
    return datetime.now(UTC)


class Word(db.Model):
    """A vocabulary entry."""

    __tablename__ = "words"

    id: Mapped[int] = mapped_column(primary_key=True)
    german: Mapped[str] = mapped_column(String(120), nullable=False)
    english: Mapped[str] = mapped_column(String(120), nullable=False)
    # Article for nouns ("der"/"die"/"das"); empty for other word types.
    article: Mapped[str] = mapped_column(String(3), default="")
    plural: Mapped[str] = mapped_column(String(120), default="")
    example_de: Mapped[str] = mapped_column(String(255), default="")
    example_en: Mapped[str] = mapped_column(String(255), default="")
    cefr_level: Mapped[str] = mapped_column(String(2), default="A1", index=True)
    category: Mapped[str] = mapped_column(String(60), default="general", index=True)

    progress: Mapped[WordProgress | None] = relationship(
        back_populates="word", uselist=False, cascade="all, delete-orphan"
    )

    @property
    def display(self) -> str:
        """The word as a learner should memorise it, e.g. 'das Haus'."""
        return f"{self.article} {self.german}".strip()

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        return f"<Word {self.display!r}>"


class WordProgress(db.Model):
    """How well the (single) learner knows a given word."""

    __tablename__ = "word_progress"

    id: Mapped[int] = mapped_column(primary_key=True)
    word_id: Mapped[int] = mapped_column(ForeignKey("words.id"), unique=True)
    times_reviewed: Mapped[int] = mapped_column(default=0)
    times_correct: Mapped[int] = mapped_column(default=0)
    is_learned: Mapped[bool] = mapped_column(default=False)
    last_reviewed: Mapped[datetime | None] = mapped_column(default=None)

    word: Mapped[Word] = relationship(back_populates="progress")

    @property
    def accuracy(self) -> float:
        if self.times_reviewed == 0:
            return 0.0
        return round(self.times_correct / self.times_reviewed * 100, 1)


class GrammarTopic(db.Model):
    """A grammar lesson with an explanation and study tips."""

    __tablename__ = "grammar_topics"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(120), nullable=False)
    cefr_level: Mapped[str] = mapped_column(String(2), default="A1", index=True)
    summary: Mapped[str] = mapped_column(String(255), default="")
    explanation: Mapped[str] = mapped_column(Text, default="")
    tips: Mapped[str] = mapped_column(Text, default="")
    example: Mapped[str] = mapped_column(Text, default="")

    def __repr__(self) -> str:  # pragma: no cover
        return f"<GrammarTopic {self.title!r}>"


class QuizQuestion(db.Model):
    """A single multiple-choice question used by the quiz feature."""

    __tablename__ = "quiz_questions"

    id: Mapped[int] = mapped_column(primary_key=True)
    skill: Mapped[str] = mapped_column(String(20), default="vocab", index=True)  # vocab | grammar
    cefr_level: Mapped[str] = mapped_column(String(2), default="A1", index=True)
    question: Mapped[str] = mapped_column(String(255), nullable=False)
    choices: Mapped[list[str]] = mapped_column(JSON, default=list)
    correct_index: Mapped[int] = mapped_column(default=0)
    explanation: Mapped[str] = mapped_column(String(255), default="")

    @property
    def correct_answer(self) -> str:
        try:
            return self.choices[self.correct_index]
        except (IndexError, TypeError):
            return ""


class QuizAttempt(db.Model):
    """The result of one completed quiz (used for progress tracking)."""

    __tablename__ = "quiz_attempts"

    id: Mapped[int] = mapped_column(primary_key=True)
    created_at: Mapped[datetime] = mapped_column(default=_now)
    skill: Mapped[str] = mapped_column(String(20), default="mixed")
    cefr_level: Mapped[str] = mapped_column(String(10), default="all")
    score: Mapped[int] = mapped_column(default=0)
    total: Mapped[int] = mapped_column(default=0)

    @property
    def percentage(self) -> int:
        if self.total == 0:
            return 0
        return round(self.score / self.total * 100)


class WritingPrompt(db.Model):
    """A writing task the learner can practise (Goethe-style)."""

    __tablename__ = "writing_prompts"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(120), nullable=False)
    cefr_level: Mapped[str] = mapped_column(String(2), default="A1", index=True)
    prompt: Mapped[str] = mapped_column(Text, nullable=False)
    min_words: Mapped[int] = mapped_column(default=30)


class WritingSubmission(db.Model):
    """A piece of writing the learner submitted plus the AI feedback."""

    __tablename__ = "writing_submissions"

    id: Mapped[int] = mapped_column(primary_key=True)
    created_at: Mapped[datetime] = mapped_column(default=_now)
    prompt_id: Mapped[int | None] = mapped_column(ForeignKey("writing_prompts.id"), default=None)
    prompt_text: Mapped[str] = mapped_column(Text, default="")
    student_text: Mapped[str] = mapped_column(Text, nullable=False)
    corrected_text: Mapped[str] = mapped_column(Text, default="")
    feedback: Mapped[str] = mapped_column(Text, default="")
    score: Mapped[int | None] = mapped_column(default=None)

    prompt: Mapped[WritingPrompt | None] = relationship()

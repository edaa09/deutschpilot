"""Progress tracking: vocabulary, quiz results and writing over time."""

from __future__ import annotations

from flask import Blueprint, render_template
from sqlalchemy import func

from app.extensions import db
from app.models import CEFR_LEVELS, QuizAttempt, Word, WordProgress, WritingSubmission

progress_bp = Blueprint("progress", __name__)


@progress_bp.get("/")
def index() -> str:
    # Vocabulary progress per level.
    vocab_by_level = []
    for level in CEFR_LEVELS:
        total = db.session.scalar(
            db.select(func.count()).select_from(Word).where(Word.cefr_level == level)
        )
        learned = db.session.scalar(
            db.select(func.count())
            .select_from(WordProgress)
            .join(Word)
            .where(Word.cefr_level == level, WordProgress.is_learned.is_(True))
        )
        vocab_by_level.append(
            {
                "level": level,
                "total": total or 0,
                "learned": learned or 0,
                "percent": round((learned or 0) / total * 100) if total else 0,
            }
        )

    # Quiz history.
    attempts = db.session.scalars(
        db.select(QuizAttempt).order_by(QuizAttempt.created_at.desc())
    ).all()
    avg_quiz = round(sum(a.percentage for a in attempts) / len(attempts)) if attempts else 0

    # Writing history.
    submissions = db.session.scalars(
        db.select(WritingSubmission).order_by(WritingSubmission.created_at.desc())
    ).all()
    scored = [s.score for s in submissions if s.score is not None]
    avg_writing = round(sum(scored) / len(scored)) if scored else 0

    return render_template(
        "progress/index.html",
        vocab_by_level=vocab_by_level,
        attempts=attempts,
        avg_quiz=avg_quiz,
        submissions=submissions,
        avg_writing=avg_writing,
    )

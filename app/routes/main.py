"""Home / dashboard."""

from __future__ import annotations

from flask import Blueprint, render_template
from sqlalchemy import func

from app.extensions import db
from app.models import QuizAttempt, Word, WordProgress, WritingSubmission

main_bp = Blueprint("main", __name__)


@main_bp.get("/")
def index() -> str:
    stats = {
        "total_words": db.session.scalar(select_count(Word)),
        "learned_words": db.session.scalar(
            db.select(func.count())
            .select_from(WordProgress)
            .where(WordProgress.is_learned.is_(True))
        ),
        "quizzes_taken": db.session.scalar(select_count(QuizAttempt)),
        "writing_pieces": db.session.scalar(select_count(WritingSubmission)),
    }
    recent_quiz = db.session.scalars(
        db.select(QuizAttempt).order_by(QuizAttempt.created_at.desc()).limit(5)
    ).all()
    return render_template("index.html", stats=stats, recent_quiz=recent_quiz)


def select_count(model: type) -> object:
    """Small helper: SELECT COUNT(*) FROM <model>."""
    return db.select(func.count()).select_from(model)

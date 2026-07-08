"""Vocabulary browser and 'mark as learned' tracking."""

from __future__ import annotations

from datetime import UTC, datetime

from flask import Blueprint, flash, redirect, render_template, request, url_for
from werkzeug.wrappers.response import Response

from app.extensions import db
from app.models import CEFR_LEVELS, Word, WordProgress

vocabulary_bp = Blueprint("vocabulary", __name__)


@vocabulary_bp.get("/")
def index() -> str:
    level = request.args.get("level", "")
    category = request.args.get("category", "")

    query = db.select(Word).order_by(Word.cefr_level, Word.german)
    if level in CEFR_LEVELS:
        query = query.where(Word.cefr_level == level)
    if category:
        query = query.where(Word.category == category)

    words = db.session.scalars(query).all()
    categories = db.session.scalars(
        db.select(Word.category).distinct().order_by(Word.category)
    ).all()

    return render_template(
        "vocabulary/index.html",
        words=words,
        levels=CEFR_LEVELS,
        categories=categories,
        selected_level=level,
        selected_category=category,
    )


@vocabulary_bp.post("/<int:word_id>/toggle")
def toggle_learned(word_id: int) -> Response:
    """Mark a word as learned or not learned."""
    word = db.get_or_404(Word, word_id)
    progress = word.progress
    if progress is None:
        # Column defaults only apply on INSERT, so set starting values here.
        progress = WordProgress(
            word_id=word.id, times_reviewed=0, times_correct=0, is_learned=False
        )
    progress.is_learned = not progress.is_learned
    progress.times_reviewed += 1
    if progress.is_learned:
        progress.times_correct += 1
    progress.last_reviewed = datetime.now(UTC)

    db.session.add(progress)
    db.session.commit()

    flash(
        f"'{word.display}' marked as {'learned' if progress.is_learned else 'still learning'}.",
        "success",
    )
    return redirect(request.referrer or url_for("vocabulary.index"))

"""Multiple-choice quiz with scoring and progress recording."""

from __future__ import annotations

import random

from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from werkzeug.wrappers.response import Response

from app.extensions import db
from app.models import CEFR_LEVELS, QuizAttempt, QuizQuestion

quiz_bp = Blueprint("quiz", __name__)

SKILLS = ("mixed", "vocab", "grammar")
MAX_QUESTIONS = 10


@quiz_bp.get("/")
def index() -> str:
    """Show the quiz setup form."""
    return render_template("quiz/index.html", levels=CEFR_LEVELS, skills=SKILLS)


@quiz_bp.post("/start")
def start() -> str | Response:
    """Build a quiz from the chosen filters and store it in the session."""
    skill = request.form.get("skill", "mixed")
    level = request.form.get("level", "all")

    query = db.select(QuizQuestion)
    if skill in ("vocab", "grammar"):
        query = query.where(QuizQuestion.skill == skill)
    if level in CEFR_LEVELS:
        query = query.where(QuizQuestion.cefr_level == level)

    questions = list(db.session.scalars(query).all())
    if not questions:
        flash("No questions match those filters yet. Try 'mixed' and 'all levels'.", "error")
        return redirect(url_for("quiz.index"))

    random.shuffle(questions)
    questions = questions[:MAX_QUESTIONS]

    session["quiz_ids"] = [q.id for q in questions]
    session["quiz_skill"] = skill
    session["quiz_level"] = level

    return render_template("quiz/play.html", questions=questions)


@quiz_bp.post("/submit")
def submit() -> str | Response:
    """Grade the submitted answers and record the attempt."""
    question_ids = session.get("quiz_ids", [])
    if not question_ids:
        flash("Your quiz has expired. Please start a new one.", "error")
        return redirect(url_for("quiz.index"))

    questions = db.session.scalars(
        db.select(QuizQuestion).where(QuizQuestion.id.in_(question_ids))
    ).all()

    results = []
    score = 0
    for question in questions:
        given = request.form.get(f"q{question.id}")
        given_index = int(given) if given is not None and given.isdigit() else -1
        is_correct = given_index == question.correct_index
        if is_correct:
            score += 1
        results.append(
            {
                "question": question,
                "given_index": given_index,
                "is_correct": is_correct,
            }
        )

    attempt = QuizAttempt(
        skill=session.get("quiz_skill", "mixed"),
        cefr_level=session.get("quiz_level", "all"),
        score=score,
        total=len(questions),
    )
    db.session.add(attempt)
    db.session.commit()

    for key in ("quiz_ids", "quiz_skill", "quiz_level"):
        session.pop(key, None)

    return render_template("quiz/result.html", results=results, attempt=attempt)

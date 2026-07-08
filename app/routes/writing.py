"""Writing practice with AI correction."""

from __future__ import annotations

from flask import Blueprint, flash, redirect, render_template, request, url_for
from werkzeug.wrappers.response import Response

from app.ai import correct_writing
from app.extensions import db
from app.models import WritingPrompt, WritingSubmission

writing_bp = Blueprint("writing", __name__)


@writing_bp.get("/")
def index() -> str:
    prompts = db.session.scalars(
        db.select(WritingPrompt).order_by(WritingPrompt.cefr_level, WritingPrompt.title)
    ).all()
    recent = db.session.scalars(
        db.select(WritingSubmission).order_by(WritingSubmission.created_at.desc()).limit(5)
    ).all()
    return render_template("writing/index.html", prompts=prompts, recent=recent)


@writing_bp.get("/task/<int:prompt_id>")
def task(prompt_id: int) -> str:
    prompt = db.get_or_404(WritingPrompt, prompt_id)
    return render_template("writing/editor.html", prompt=prompt)


@writing_bp.get("/free")
def free() -> str:
    return render_template("writing/editor.html", prompt=None)


@writing_bp.post("/submit")
def submit() -> Response:
    text = (request.form.get("text") or "").strip()
    if not text:
        flash("Please write some text before submitting.", "error")
        return redirect(request.referrer or url_for("writing.index"))

    prompt_id = request.form.get("prompt_id")
    prompt = (
        db.session.get(WritingPrompt, int(prompt_id)) if prompt_id and prompt_id.isdigit() else None
    )
    level = prompt.cefr_level if prompt else request.form.get("level", "A1")

    feedback = correct_writing(text, level=level, prompt_text=prompt.prompt if prompt else "")

    submission = WritingSubmission(
        prompt_id=prompt.id if prompt else None,
        prompt_text=prompt.prompt if prompt else "",
        student_text=text,
        corrected_text=feedback.corrected_text,
        feedback=feedback.feedback,
        score=feedback.score,
    )
    db.session.add(submission)
    db.session.commit()

    return redirect(url_for("writing.result", submission_id=submission.id))


@writing_bp.get("/result/<int:submission_id>")
def result(submission_id: int) -> str:
    submission = db.get_or_404(WritingSubmission, submission_id)
    return render_template("writing/result.html", submission=submission)

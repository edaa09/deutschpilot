"""Grammar topics: a browsable list and a detail page for each topic."""

from __future__ import annotations

from flask import Blueprint, render_template, request

from app.extensions import db
from app.models import CEFR_LEVELS, GrammarTopic

grammar_bp = Blueprint("grammar", __name__)


@grammar_bp.get("/")
def index() -> str:
    level = request.args.get("level", "")
    query = db.select(GrammarTopic).order_by(GrammarTopic.cefr_level, GrammarTopic.title)
    if level in CEFR_LEVELS:
        query = query.where(GrammarTopic.cefr_level == level)
    topics = db.session.scalars(query).all()
    return render_template(
        "grammar/index.html",
        topics=topics,
        levels=CEFR_LEVELS,
        selected_level=level,
    )


@grammar_bp.get("/<int:topic_id>")
def detail(topic_id: int) -> str:
    topic = db.get_or_404(GrammarTopic, topic_id)
    return render_template("grammar/detail.html", topic=topic)

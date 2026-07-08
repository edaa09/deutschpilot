"""End-to-end tests for the main user flows."""

from __future__ import annotations

from flask import Flask
from flask.testing import FlaskClient

from app.extensions import db
from app.models import QuizAttempt, WordProgress, WritingSubmission


def test_home_page(client: FlaskClient) -> None:
    resp = client.get("/")
    assert resp.status_code == 200
    assert b"Goethe" in resp.data


def test_unknown_page_returns_404(client: FlaskClient) -> None:
    resp = client.get("/does-not-exist")
    assert resp.status_code == 404


def test_vocabulary_list_and_filter(client: FlaskClient) -> None:
    assert client.get("/vocabulary/").status_code == 200
    resp = client.get("/vocabulary/?level=B1")
    assert resp.status_code == 200
    assert b"Umwelt" in resp.data


def test_vocabulary_toggle_records_progress(client: FlaskClient, app: Flask) -> None:
    client.post("/vocabulary/1/toggle", follow_redirects=True)
    progress = db.session.get(WordProgress, 1)
    assert progress is not None
    assert progress.is_learned is True
    assert progress.times_reviewed == 1


def test_grammar_detail(client: FlaskClient) -> None:
    resp = client.get("/grammar/1")
    assert resp.status_code == 200
    assert b"Explanation" in resp.data


def test_quiz_full_flow_scores_and_records(client: FlaskClient, app: Flask) -> None:
    # Start a quiz so the session holds the question ids.
    client.post("/quiz/start", data={"skill": "mixed", "level": "all"})
    with client.session_transaction() as sess:
        ids = sess["quiz_ids"]
    assert ids

    from app.models import QuizQuestion

    # Answer every question correctly.
    form = {}
    for qid in ids:
        question = db.session.get(QuizQuestion, qid)
        form[f"q{qid}"] = str(question.correct_index)

    resp = client.post("/quiz/submit", data=form)
    assert resp.status_code == 200
    assert b"result" in resp.data.lower()

    attempt = db.session.scalar(db.select(QuizAttempt))
    assert attempt is not None
    assert attempt.score == attempt.total == len(ids)


def test_writing_submit_creates_submission(client: FlaskClient, app: Flask) -> None:
    resp = client.post(
        "/writing/submit",
        data={"text": "Ich heisse Anna und ich wohne in Berlin.", "level": "A1"},
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b"Feedback" in resp.data
    submission = db.session.scalar(db.select(WritingSubmission))
    assert submission is not None
    assert submission.student_text.startswith("Ich heisse Anna")


def test_progress_page(client: FlaskClient) -> None:
    resp = client.get("/progress/")
    assert resp.status_code == 200
    assert b"Your progress" in resp.data

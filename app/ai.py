"""AI writing correction.

The app asks an AI model to act like a friendly Goethe examiner: it returns a
corrected version of the text, a short piece of feedback, and a score out of
100.

To keep the project easy to run for anyone who clones it, this module works in
two modes:

* **Real mode** - when an ``OPENAI_API_KEY`` is configured, it calls the OpenAI
  API and asks for a structured JSON reply.
* **Offline mode** - when no key is set (or the API call fails), it falls back
  to a small rule-based corrector so the feature still works locally.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass

from flask import current_app

SYSTEM_PROMPT = (
    "You are a friendly, encouraging examiner for the Goethe German exams. "
    "The student is preparing for level {level}. Correct their German text and "
    "reply ONLY with a JSON object using exactly these keys:\n"
    '  "corrected_text": the corrected German text,\n'
    '  "feedback": 2-4 short, encouraging sentences in English about the main '
    "mistakes and how to improve,\n"
    '  "score": an integer from 0 to 100 estimating how good the writing is for '
    "level {level}.\n"
    "Do not add any text outside the JSON object."
)


@dataclass
class WritingFeedback:
    """The result of correcting a piece of writing."""

    corrected_text: str
    feedback: str
    score: int
    source: str  # "ai" or "offline" - shown in the UI so it is transparent


def correct_writing(
    student_text: str, *, level: str = "A1", prompt_text: str = ""
) -> WritingFeedback:
    """Return feedback for ``student_text``.

    Uses the OpenAI API when a key is configured, otherwise the offline
    corrector. Never raises for API problems - it degrades gracefully.
    """
    student_text = student_text.strip()
    if not student_text:
        return WritingFeedback("", "Please write something first.", 0, "offline")

    api_key = current_app.config.get("OPENAI_API_KEY", "")
    if api_key:
        try:
            return _correct_with_openai(student_text, level, prompt_text, api_key)
        except Exception as exc:  # noqa: BLE001 - any failure -> safe fallback
            current_app.logger.warning("AI correction failed, using offline mode: %s", exc)

    return _correct_offline(student_text, level)


def _correct_with_openai(text: str, level: str, prompt_text: str, api_key: str) -> WritingFeedback:
    from openai import OpenAI

    client = OpenAI(api_key=api_key)
    model = current_app.config.get("OPENAI_MODEL", "gpt-4o-mini")

    user_content = text if not prompt_text else f"Task: {prompt_text}\n\nStudent text:\n{text}"
    response = client.chat.completions.create(
        model=model,
        temperature=0.2,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT.format(level=level)},
            {"role": "user", "content": user_content},
        ],
    )
    data = json.loads(response.choices[0].message.content or "{}")
    return WritingFeedback(
        corrected_text=str(data.get("corrected_text", text)).strip(),
        feedback=str(data.get("feedback", "")).strip(),
        score=_clamp_score(data.get("score", 0)),
        source="ai",
    )


def _correct_offline(text: str, level: str) -> WritingFeedback:
    """A small, deterministic corrector used when no API key is available.

    It cannot understand German grammar, but it applies a few safe formatting
    fixes and gives honest, generic guidance - enough to demonstrate the
    feature offline.
    """
    corrected = _tidy_text(text)
    words = re.findall(r"\b\w+\b", text, flags=re.UNICODE)
    word_count = len(words)
    sentences = [s for s in re.split(r"[.!?]+", text) if s.strip()]

    notes: list[str] = []
    if corrected != text:
        notes.append("I tidied up spacing, capitalisation and punctuation.")
    if word_count < 30:
        notes.append(f"Try to write more - you used {word_count} words; aim for at least 30.")
    else:
        notes.append(f"Good length: {word_count} words across {len(sentences)} sentence(s).")
    if not re.search(r"[äöüÄÖÜß]", text):
        notes.append("Remember German special letters (ä, ö, ü, ß) where they belong.")
    notes.append("Add your OpenAI API key to get detailed, level-specific corrections.")

    score = _clamp_score(40 + min(word_count, 60))  # rough, length-based estimate
    return WritingFeedback(corrected, " ".join(notes), score, "offline")


def _tidy_text(text: str) -> str:
    text = re.sub(r"\s+", " ", text).strip()
    text = re.sub(r"\s+([.,!?;:])", r"\1", text)  # no space before punctuation
    if text and text[0].islower():
        text = text[0].upper() + text[1:]
    if text and text[-1] not in ".!?":
        text += "."
    return text


def _clamp_score(value: object) -> int:
    try:
        score = int(float(value))  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return 0
    return max(0, min(100, score))

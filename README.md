# DeutschPilot

A friendly web app for preparing for the **Goethe German exams (levels A1–B2)**.

I built DeutschPilot while studying for my own Goethe exam. It brings the four
things I practise most into one small, calm app: **vocabulary**, **grammar**,
**quizzes**, and **writing with AI feedback** — plus simple **progress tracking**
so I can see how I'm improving.

## Features

- **Vocabulary** — browse words with their article, plural, and an example
  sentence. Mark words as "learned" to track them.
- **Grammar** — short, clear lessons with study tips, filtered by level.
- **Quiz** — multiple-choice quizzes for vocabulary and grammar, with instant
  scoring and explanations.
- **Writing** — write real Goethe-style tasks and get AI corrections, a
  corrected version of your text, comments, and a score out of 100.
- **Progress** — see how many words you've learned, your average quiz score,
  and your writing history.

The writing feature uses the OpenAI API when a key is configured. **Without a
key it automatically falls back to a built-in offline corrector**, so the app
works for anyone who clones it.

## Tech stack

- **Python** + **Flask** (application-factory pattern, blueprints)
- **SQLite** with **SQLAlchemy** (Flask-SQLAlchemy)
- **Jinja2** templates, plain **HTML/CSS**, and a little **vanilla JavaScript**
- **OpenAI** API for writing correction (optional)
- **pytest** for tests

## Project structure

```
deutschpilot/
├── app/
│   ├── __init__.py      # create_app() application factory
│   ├── config.py        # configuration (reads from .env)
│   ├── extensions.py    # the SQLAlchemy instance
│   ├── models.py        # database models
│   ├── ai.py            # AI writing correction (+ offline fallback)
│   ├── seed.py          # starter content + `flask seed` command
│   ├── routes/          # one blueprint per feature
│   ├── templates/       # Jinja2 templates
│   └── static/          # CSS and JavaScript
├── tests/               # pytest test suite
├── main.py              # entry point
├── requirements.txt
└── .env.example
```

## Getting started

**1. Clone and create a virtual environment**

```bash
git clone https://github.com/edaa09/deutschpilot.git
cd deutschpilot
python -m venv .venv
source .venv/bin/activate      # on Windows: .venv\Scripts\activate
```

**2. Install dependencies**

```bash
pip install -r requirements.txt
```

**3. Configure (optional)**

```bash
cp .env.example .env
# Open .env and add an OPENAI_API_KEY if you want real AI corrections.
# You can skip this entirely — the app runs with an offline corrector.
```

**4. Add the starter learning content**

```bash
flask --app main seed
```

**5. Run the app**

```bash
flask --app main run --debug
# then open http://127.0.0.1:5000
```

## Running the tests

```bash
pip install -r requirements-dev.txt
pytest
```

## Ideas for future versions

These were intentionally left out of version 1 to keep it focused and
understandable, but would be natural next steps:

- User accounts, so several people can track their own progress
- Spaced-repetition review for vocabulary
- Listening and speaking practice
- Support for the higher levels (C1, C2)

## License

MIT — feel free to learn from it.

"""Route blueprints.

Each feature lives in its own module/blueprint so the app stays easy to read.
Views are kept thin: they fetch data, do a little logic, and render a template.
"""

from __future__ import annotations

from flask import Flask


def register_blueprints(app: Flask) -> None:
    from app.routes.grammar import grammar_bp
    from app.routes.main import main_bp
    from app.routes.progress import progress_bp
    from app.routes.quiz import quiz_bp
    from app.routes.vocabulary import vocabulary_bp
    from app.routes.writing import writing_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(vocabulary_bp, url_prefix="/vocabulary")
    app.register_blueprint(grammar_bp, url_prefix="/grammar")
    app.register_blueprint(quiz_bp, url_prefix="/quiz")
    app.register_blueprint(writing_bp, url_prefix="/writing")
    app.register_blueprint(progress_bp, url_prefix="/progress")

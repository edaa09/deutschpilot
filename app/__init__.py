"""DeutschPilot - a study companion for the Goethe German exams (A1-B2).

This package uses the Flask "application factory" pattern: `create_app()`
builds and configures the app. That keeps configuration in one place and makes
testing easy.
"""

from __future__ import annotations

import os

from flask import Flask, render_template

from app.config import config_by_name
from app.extensions import db


def create_app(config_name: str | None = None) -> Flask:
    """Create and configure the Flask application."""
    config_name = config_name or os.environ.get("FLASK_ENV", "development")
    config_class = config_by_name.get(config_name, config_by_name["development"])

    app = Flask(__name__)
    app.config.from_object(config_class)

    # SQLite (relative path) lives in the instance folder; make sure it exists.
    os.makedirs(app.instance_path, exist_ok=True)

    db.init_app(app)

    _register_blueprints(app)
    _register_error_pages(app)
    _register_cli(app)

    # Create tables on first run. For a small SQLite project this is simpler
    # than a full migration tool, which we can add later if the schema grows.
    with app.app_context():
        db.create_all()

    return app


def _register_blueprints(app: Flask) -> None:
    from app.routes import register_blueprints

    register_blueprints(app)


def _register_error_pages(app: Flask) -> None:
    @app.errorhandler(404)
    def not_found(_error: object) -> tuple[str, int]:
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def server_error(_error: object) -> tuple[str, int]:
        return render_template("errors/500.html"), 500


def _register_cli(app: Flask) -> None:
    from app.seed import register_cli

    register_cli(app)

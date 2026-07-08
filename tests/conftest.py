"""Shared pytest fixtures."""

from __future__ import annotations

from collections.abc import Iterator

import pytest
from flask import Flask
from flask.testing import FlaskClient

from app import create_app
from app.extensions import db
from app.seed import seed_database


@pytest.fixture
def app() -> Iterator[Flask]:
    """A fresh, seeded app using the in-memory test database."""
    application = create_app("testing")
    with application.app_context():
        seed_database()
        yield application
        db.session.remove()


@pytest.fixture
def client(app: Flask) -> FlaskClient:
    return app.test_client()

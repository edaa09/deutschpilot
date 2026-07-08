"""Shared Flask extensions.

Defined here (without an app) and initialised inside the app factory so we can
create separate app instances for the tests.
"""

from __future__ import annotations

from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Base class for all database models."""


db = SQLAlchemy(model_class=Base)

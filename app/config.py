"""Application configuration.

Settings are read from environment variables (loaded from a `.env` file in
development). Keeping this in one small module makes it easy to see everything
the app can be configured with.
"""

from __future__ import annotations

import os

from dotenv import load_dotenv

# Load variables from a local .env file if present (no-op in production).
load_dotenv()

BASE_DIR = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))


class Config:
    """Base configuration shared by every environment."""

    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-change-me")
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "sqlite:///deutschpilot.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # AI writing correction. When no key is set, the app falls back to an
    # offline mock so it still runs for anyone cloning the repo.
    OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")
    OPENAI_MODEL = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")


class DevConfig(Config):
    DEBUG = True


class TestConfig(Config):
    TESTING = True
    # In-memory database keeps tests fast and isolated.
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    # Force the offline corrector so tests never hit the network.
    OPENAI_API_KEY = ""


class ProdConfig(Config):
    DEBUG = False


config_by_name = {
    "development": DevConfig,
    "testing": TestConfig,
    "production": ProdConfig,
}

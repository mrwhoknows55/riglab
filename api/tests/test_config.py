"""Tests for app.core.config.Settings."""

import pytest
from pydantic import ValidationError

from app.core.config import Settings


def test_settings_requires_openrouter_api_key(monkeypatch):
    monkeypatch.delenv("RIGLAB_OPENROUTER_API_KEY", raising=False)
    monkeypatch.setenv("RIGLAB_OPENROUTER_MODEL", "some-model")
    with pytest.raises(ValidationError):
        Settings(_env_file=None)


def test_settings_requires_openrouter_model(monkeypatch):
    monkeypatch.setenv("RIGLAB_OPENROUTER_API_KEY", "some-key")
    monkeypatch.delenv("RIGLAB_OPENROUTER_MODEL", raising=False)
    with pytest.raises(ValidationError):
        Settings(_env_file=None)


def test_settings_loads_openrouter_values_from_env(monkeypatch):
    monkeypatch.setenv("RIGLAB_OPENROUTER_API_KEY", "some-key")
    monkeypatch.setenv("RIGLAB_OPENROUTER_MODEL", "some-model")
    settings = Settings(_env_file=None)
    assert settings.openrouter_api_key == "some-key"
    assert settings.openrouter_model == "some-model"

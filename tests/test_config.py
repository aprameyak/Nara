import pytest

from nara.utils import config


def test_ollama_needs_no_api_key(monkeypatch):
    monkeypatch.setattr(config, "LLM_BACKEND", "ollama")
    config.validate()


def test_claude_requires_anthropic_key(monkeypatch):
    monkeypatch.setattr(config, "LLM_BACKEND", "claude")
    monkeypatch.setattr(config, "ANTHROPIC_API_KEY", "")
    with pytest.raises(ValueError, match="ANTHROPIC_API_KEY"):
        config.validate()


def test_claude_passes_with_anthropic_key(monkeypatch):
    monkeypatch.setattr(config, "LLM_BACKEND", "claude")
    monkeypatch.setattr(config, "ANTHROPIC_API_KEY", "sk-ant-test")
    config.validate()


def test_featherless_requires_api_key(monkeypatch):
    monkeypatch.setattr(config, "LLM_BACKEND", "featherless")
    monkeypatch.setattr(config, "FEATHERLESS_API_KEY", "")
    with pytest.raises(ValueError, match="FEATHERLESS_API_KEY"):
        config.validate()


def test_featherless_passes_with_api_key(monkeypatch):
    monkeypatch.setattr(config, "LLM_BACKEND", "featherless")
    monkeypatch.setattr(config, "FEATHERLESS_API_KEY", "fw-test")
    config.validate()


def test_unknown_backend_rejected(monkeypatch):
    monkeypatch.setattr(config, "LLM_BACKEND", "not-a-backend")
    with pytest.raises(ValueError, match="not valid"):
        config.validate()

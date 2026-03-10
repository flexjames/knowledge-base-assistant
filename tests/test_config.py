import pytest
from pydantic import ValidationError


def make_settings(monkeypatch, extra=None):
    """Helper to create Settings with required env vars set."""
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-anthropic-key")
    monkeypatch.setenv("OPENAI_API_KEY", "test-openai-key")
    if extra:
        for k, v in extra.items():
            monkeypatch.setenv(k, v)
    # Import after env is set so module-level singleton picks up vars
    import importlib
    import src.config as config_module
    importlib.reload(config_module)
    return config_module.Settings()


def test_settings_loads_required_vars(monkeypatch):
    settings = make_settings(monkeypatch)
    assert settings.anthropic_api_key.get_secret_value() == "test-anthropic-key"
    assert settings.openai_api_key.get_secret_value() == "test-openai-key"


def test_settings_applies_defaults(monkeypatch):
    settings = make_settings(monkeypatch)
    assert settings.embedding_model == "text-embedding-3-small"
    assert settings.generation_model == "claude-sonnet-4-20250514"
    assert settings.rerank_model == "claude-haiku-4-5-20251001"
    assert settings.chroma_db_path == "./chroma_db"
    assert settings.chunk_size == 500
    assert settings.chunk_overlap == 50
    assert settings.log_level == "INFO"


def test_settings_env_override(monkeypatch):
    settings = make_settings(monkeypatch, {"CHUNK_SIZE": "800"})
    assert settings.chunk_size == 800


def test_settings_missing_anthropic_key(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.setenv("OPENAI_API_KEY", "test-openai-key")
    with pytest.raises((ValidationError, Exception)):
        import importlib
        import src.config as config_module
        importlib.reload(config_module)
        config_module.Settings()


def test_settings_missing_openai_key(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-anthropic-key")
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    with pytest.raises((ValidationError, Exception)):
        import importlib
        import src.config as config_module
        importlib.reload(config_module)
        config_module.Settings()


def test_api_keys_not_in_repr(monkeypatch):
    settings = make_settings(monkeypatch)
    output = repr(settings)
    assert "test-anthropic-key" not in output
    assert "test-openai-key" not in output

## ADDED Requirements

### Requirement: Settings loads all environment variables at startup
The system SHALL provide a `Settings` class in `src/config.py` using `pydantic-settings` that reads configuration from a `.env` file and environment variables. The `Settings` class SHALL be instantiated once as a module-level singleton (`settings = Settings()`).

#### Scenario: All required variables present
- **WHEN** `ANTHROPIC_API_KEY` and `OPENAI_API_KEY` are set in the environment
- **THEN** `Settings()` instantiates without error and exposes all fields with correct types and defaults

#### Scenario: Required variable missing
- **WHEN** `ANTHROPIC_API_KEY` or `OPENAI_API_KEY` is absent from the environment
- **THEN** instantiating `Settings()` raises a `pydantic_settings.ValidationError` immediately at startup

### Requirement: Settings exposes typed fields with documented defaults
The `Settings` class SHALL expose the following fields:

| Field | Type | Required | Default |
|-------|------|----------|---------|
| `anthropic_api_key` | `str` | Yes | — |
| `openai_api_key` | `str` | Yes | — |
| `embedding_model` | `str` | No | `text-embedding-3-small` |
| `generation_model` | `str` | No | `claude-sonnet-4-20250514` |
| `rerank_model` | `str` | No | `claude-haiku-4-5-20251001` |
| `chroma_db_path` | `str` | No | `./chroma_db` |
| `chunk_size` | `int` | No | `500` |
| `chunk_overlap` | `int` | No | `50` |
| `log_level` | `str` | No | `INFO` |

#### Scenario: Default values applied when optional vars absent
- **WHEN** only `ANTHROPIC_API_KEY` and `OPENAI_API_KEY` are set
- **THEN** `settings.chunk_size` equals `500`, `settings.chunk_overlap` equals `50`, `settings.embedding_model` equals `"text-embedding-3-small"`

#### Scenario: Environment variable overrides default
- **WHEN** `CHUNK_SIZE=800` is set in the environment
- **THEN** `settings.chunk_size` equals `800`

### Requirement: API keys are never logged
The system SHALL NOT log the values of `anthropic_api_key` or `openai_api_key` in any log output, test output, or debug statements.

#### Scenario: Settings object is printed or logged
- **WHEN** `settings` is converted to string or repr
- **THEN** API key values are masked or excluded from output

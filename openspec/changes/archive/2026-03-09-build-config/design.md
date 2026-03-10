## Context

This is a greenfield project with no source code yet. Every future module (`embeddings.py`, `vector_store.py`, `retriever.py`, `generator.py`, `rag.py`, `main.py`) will import from `config.py` and `models.py`. These two files are the foundation — nothing else can be built until they exist.

The application reads configuration from environment variables (`.env` file), validated at startup via Pydantic Settings. All API request/response shapes are defined as Pydantic models in a single location so they can be shared across the full stack without duplication.

## Goals / Non-Goals

**Goals:**
- Create `src/config.py` with a `Settings` class that loads and validates all env vars at startup
- Create `src/models.py` with all shared Pydantic v2 request/response schemas
- Create `src/__init__.py` to make `src` a Python package
- Create `.env.example` documenting every variable with defaults
- Write tests for both modules before implementation (TDD)

**Non-Goals:**
- Database connection setup (handled in `vector_store.py`)
- API route definitions (handled in `main.py`)
- Any business logic — this layer is pure configuration and data shapes

## Decisions

### Decision 1: Single `Settings` class, fail-fast on missing required vars

**Choice:** One `Settings` class in `config.py` using `pydantic-settings` with `model_config = SettingsConfigDict(env_file=".env")`. Missing `ANTHROPIC_API_KEY` or `OPENAI_API_KEY` raises a `ValidationError` at startup.

**Rationale:** Failing at startup with a clear error is far better than a cryptic runtime failure mid-request. Pydantic Settings handles `.env` loading, type coercion, and validation in one step.

**Alternatives considered:**
- `python-dotenv` + manual validation: more boilerplate, no type safety
- Lazy loading per module: hides missing-key errors until the feature is exercised

### Decision 2: All models in one file (`models.py`)

**Choice:** All Pydantic v2 request/response schemas live in `src/models.py`. No per-module model files.

**Rationale:** The model surface is small and stable. Splitting across files at this stage adds indirection with no benefit. Centralisation makes it trivial to see the full API contract in one place, and avoids circular imports.

**Alternatives considered:**
- Per-module models (e.g., `ingest_models.py`, `query_models.py`): premature separation for this project size

### Decision 3: `ChunkMetadata` as a nested model inside `QueryResponse`

**Choice:** `Citation` holds `source`, `chunk_index`, and `text`. `ChunkMetadata` is a separate model representing the raw metadata stored alongside each vector in ChromaDB.

**Rationale:** Keeps the stored representation (`ChunkMetadata`) decoupled from the API surface (`Citation`), allowing them to evolve independently.

### Decision 4: Optional fields use `None` defaults, not empty collections

**Choice:** Fields that may be absent (e.g., re-rank results) use `Optional[X] = None` rather than `list[X] = []`.

**Rationale:** Explicit `None` signals "not provided" vs. "provided but empty", which matters for downstream conditional logic.

## Risks / Trade-offs

- [Risk] Pydantic v2 breaking changes vs v1 syntax → Mitigation: use v2 field syntax (`model_config`, `Field(default=...)`) from the start; pin `pydantic>=2.0` in `requirements.txt`
- [Risk] `.env` not present in CI/CD → Mitigation: `.env.example` serves as documentation; tests mock env vars directly via `monkeypatch` or `os.environ` overrides
- [Risk] Model field drift (API contract changes without updating models) → Mitigation: all routes import from `models.py` — a field change here breaks compilation everywhere it matters

## Migration Plan

No migration needed — this is greenfield. Files are created fresh:
1. Write tests (`tests/test_config.py`, `tests/test_models.py`)
2. Create `src/__init__.py` 
3. Create `src/config.py`
4. Create `src/models.py`
5. Create `.env.example`
6. Run `pytest` — all tests must pass before the change is considered done

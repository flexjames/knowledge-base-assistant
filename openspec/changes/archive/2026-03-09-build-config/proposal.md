## Why

The project has no source code yet. Before any feature can be built, the foundational configuration and data model layer must exist — every other module depends on `config.py` and `models.py` to function.

## What Changes

- Create `src/config.py` — Pydantic Settings class that reads all environment variables from `.env`
- Create `src/models.py` — all Pydantic request/response schemas used across the API and pipelines
- Create `src/__init__.py` — marks `src` as a Python package
- Create `.env.example` — documents required and optional environment variables

## Capabilities

### New Capabilities

- `app-config`: Centralised environment-variable configuration via Pydantic Settings (`Settings` class in `src/config.py`)
- `data-models`: All shared Pydantic request/response schemas (`ChunkMetadata`, `IngestRequest`, `IngestResponse`, `Citation`, `QueryRequest`, `QueryResponse`, `DocumentInfo`, `DocumentListResponse`)

### Modified Capabilities

## Impact

- No existing code is affected (greenfield)
- All future modules (`embeddings.py`, `vector_store.py`, `rag.py`, `main.py`, etc.) will import from these two files
- Tests for both modules must be written before implementation (TDD)

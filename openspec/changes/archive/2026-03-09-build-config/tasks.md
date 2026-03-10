## 1. Tests

- [x] 1.1 Create `tests/test_config.py` — test `Settings` loads required vars, applies defaults, raises `ValidationError` on missing keys, and overrides via env
- [x] 1.2 Create `tests/test_models.py` — test instantiation of all Pydantic models: `ChunkMetadata`, `Citation`, `IngestResponse`, `QueryRequest` (with defaults and overrides), `QueryResponse`, `DocumentInfo`, `DocumentListResponse`

## 2. Package Setup

- [x] 2.1 Create `src/__init__.py` — empty file to mark `src` as a Python package

## 3. Implementation

- [x] 3.1 Create `src/config.py` — `Settings` class with all env var fields, required/optional as specified, module-level `settings = Settings()` singleton
- [x] 3.2 Create `src/models.py` — all seven Pydantic v2 models: `ChunkMetadata`, `Citation`, `IngestResponse`, `QueryRequest`, `QueryResponse`, `DocumentInfo`, `DocumentListResponse`
- [x] 3.3 Create `.env.example` — document all env vars with their defaults and mark required ones clearly

## 4. Verification

- [x] 4.1 Run `pytest tests/test_config.py tests/test_models.py` — all tests must pass

# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

A RAG (Retrieval-Augmented Generation) chat application that lets users upload documents and ask questions about them. The backend serves a single-file frontend.

## Development Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Run the development server
python -m uvicorn src.main:app --reload

# Run all tests
pytest

# Run tests with coverage
pytest --cov=src

# Run a single test file
pytest tests/test_extractors.py

# Run a single test
pytest tests/test_extractors.py::test_function_name

# Bulk ingest documents via CLI
python scripts/ingest.py documents/
python scripts/ingest.py documents/file.pdf --chunk-size 800 --chunk-overlap 100
```

## Environment Setup

Copy `.env.example` to `.env` and fill in the required values:

```
ANTHROPIC_API_KEY=sk-ant-...   # Required
OPENAI_API_KEY=sk-...          # Required
```

Optional overrides (with defaults):
- `EMBEDDING_MODEL` = `text-embedding-3-small`
- `GENERATION_MODEL` = `claude-sonnet-4-20250514`
- `RERANK_MODEL` = `claude-haiku-4-5-20251001`
- `CHROMA_DB_PATH` = `./chroma_db`
- `CHUNK_SIZE` = `500`
- `CHUNK_OVERLAP` = `50`
- `LOG_LEVEL` = `INFO`

## Architecture

### Dual-Pipeline Design

**Ingestion:** `POST /api/ingest` → `rag.py` → extract text → chunk → embed (OpenAI) → store in ChromaDB

**Query:** `POST /api/query` → `rag.py` → embed query → vector search → optional re-rank (Claude Haiku) → generate answer (Claude Sonnet) → return with citations

### Module Responsibilities

| Module | Purpose |
|--------|---------|
| `src/main.py` | FastAPI app, 6 REST endpoints, serves `frontend/index.html` |
| `src/config.py` | Pydantic Settings, reads from `.env` |
| `src/models.py` | All Pydantic request/response types |
| `src/extractors.py` | Text extraction for `.pdf`, `.md`, `.txt`, `.json` |
| `src/chunker.py` | `RecursiveCharacterTextSplitter` wrapper |
| `src/embeddings.py` | OpenAI batch embedding (max 2048/call), retry logic |
| `src/vector_store.py` | ChromaDB CRUD; chunk IDs are `{source}_{chunk_index}` |
| `src/retriever.py` | Vector search + optional LLM re-ranking |
| `src/generator.py` | Claude API calls for answer generation; tracks tokens |
| `src/rag.py` | Orchestrates both pipelines |
| `src/prompts.py` | **All prompt templates** — never put prompts inline in other modules |

### Key Constraints

- **All prompts** must live in `src/prompts.py`. No inline prompts elsewhere.
- Re-ranking fetches `2x` candidates from ChromaDB, re-ranks with Claude Haiku, returns `top_k`. If JSON parse fails, fall back to vector search order.
- File size limit: 50MB (return 413 if exceeded).
- Supported file types: `.pdf`, `.md`, `.markdown`, `.txt`, `.json` (return 400 otherwise).
- OpenAI and Anthropic rate limit errors: retry 3x with exponential backoff.
- ChromaDB uses local persistent storage (no server needed).

### API Endpoints

| Method | Path | Purpose |
|--------|------|---------|
| `GET` | `/` | Serve `frontend/index.html` |
| `GET` | `/api/health` | Health check |
| `POST` | `/api/ingest` | Upload file → add to knowledge base |
| `POST` | `/api/query` | Question → answer with citations |
| `GET` | `/api/documents` | List documents with chunk counts |
| `DELETE` | `/api/documents/{filename}` | Remove document and its chunks |

### Frontend

`frontend/index.html` is a single-file vanilla JS app with drag-drop upload, chat UI, citation display, and document sidebar. Served directly by FastAPI.

## Security

Never log `.env` variable values (API keys, secrets) in application output, test output, or debug statements. Never commit `.env` to the repository.

## Git

- Use the [Conventional Commits](https://www.conventionalcommits.org/) standard for all commit messages (e.g. `feat:`, `fix:`, `chore:`, `docs:`, `test:`, `refactor:`).

## Testing

- Follow TDD principles: write tests before implementation.
- Every feature and module must have corresponding tests before the code is considered done.
- Do not mark a task complete if its tests are missing or failing.

## Development Workflow

This project uses OpenSpec for spec-driven development:
- `/opsx:explore` — discovery/thinking mode before proposing changes
- `/opsx:propose` — create a change proposal (generates design + tasks)
- `/opsx:apply` — implement the tasks from a proposal
- `/opsx:archive` — finalize and archive a completed change

Before running `/opsx:apply`, always pull the latest `main` and create a new feature branch for the work:
```bash
git checkout main && git pull origin main
git checkout -b feat/<change-name>
```

The full project specification is in `PROJECT.md` — consult it for detailed function signatures, data models, and edge case requirements.

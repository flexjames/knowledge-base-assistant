# PROJECT.md — Internal Knowledge Base Chat Assistant

## Overview

A full-stack RAG (Retrieval-Augmented Generation) application that allows users to upload company documents (PDF, Markdown, plain text) and ask natural language questions. The system chunks documents, generates embeddings, stores them in a vector database, and retrieves relevant context to answer questions with source citations.

## Goals

- Accept document uploads (PDF, Markdown, text) and process them into searchable chunks
- Generate embeddings using OpenAI and store them in ChromaDB
- Retrieve the most relevant chunks for a user's question via cosine similarity search
- Optionally re-rank retrieved results using an LLM for better relevance
- Generate answers using Claude with retrieved context, including source citations
- Expose functionality through a REST API (FastAPI)
- Provide a simple chat frontend for interacting with the knowledge base

## Tech Stack

- **Language:** Python 3.12+
- **LLM Provider:** Anthropic Claude API (answer generation)
- **Embeddings Provider:** OpenAI API (`text-embedding-3-small`)
- **Vector Database:** ChromaDB (local persistent storage)
- **Text Chunking:** `langchain-text-splitters` (RecursiveCharacterTextSplitter)
- **PDF Extraction:** `pypdf`
- **API Framework:** FastAPI + Uvicorn
- **Data Validation:** Pydantic v2
- **Config Management:** `python-dotenv`
- **Testing:** `pytest`, `pytest-asyncio`

## Project Structure

```
knowledge-base-assistant/
├── .env                        # ANTHROPIC_API_KEY, OPENAI_API_KEY
├── .env.example
├── .gitignore
├── requirements.txt
├── README.md
├── PROJECT.md
├── src/
│   ├── __init__.py
│   ├── main.py                 # FastAPI app, route definitions, startup/shutdown
│   ├── config.py               # Environment config, constants, model settings
│   ├── models.py               # Pydantic request/response models
│   ├── extractors.py           # Text extraction from PDF, Markdown, text, JSON
│   ├── chunker.py              # Document chunking with configurable strategies
│   ├── embeddings.py           # OpenAI embedding generation, batching
│   ├── vector_store.py         # ChromaDB collection management, CRUD operations
│   ├── retriever.py            # Vector search + optional LLM re-ranking
│   ├── generator.py            # Anthropic API calls for answer generation
│   ├── rag.py                  # Orchestrates the full pipeline (ingest + query)
│   └── prompts.py              # All prompt templates for generation and re-ranking
├── documents/                  # Default directory for document ingestion
│   └── sample-rewards-guide.md
├── frontend/
│   └── index.html              # Single-file chat UI with upload functionality
├── tests/
│   ├── __init__.py
│   ├── test_extractors.py
│   ├── test_chunker.py
│   ├── test_vector_store.py
│   ├── test_retriever.py
│   ├── test_rag.py
│   └── fixtures/
│       ├── sample.pdf
│       ├── sample.md
│       └── sample.txt
└── scripts/
    └── ingest.py               # CLI script for bulk document ingestion
```

## Dependencies

```
anthropic>=0.40.0
openai>=1.0.0
python-dotenv>=1.0.0
pydantic>=2.0.0
chromadb>=0.5.0
langchain-text-splitters>=0.2.0
pypdf>=4.0.0
python-frontmatter>=1.1.0
fastapi>=0.110.0
uvicorn>=0.27.0
httpx>=0.27.0
numpy>=1.26.0
pytest>=8.0.0
pytest-asyncio>=0.23.0
```

## Environment Variables

| Variable | Required | Description |
|---|---|---|
| `ANTHROPIC_API_KEY` | Yes | Anthropic API key for answer generation |
| `OPENAI_API_KEY` | Yes | OpenAI API key for embeddings |
| `EMBEDDING_MODEL` | No | OpenAI embedding model. Default: `text-embedding-3-small` |
| `GENERATION_MODEL` | No | Claude model for answers. Default: `claude-sonnet-4-20250514` |
| `RERANK_MODEL` | No | Claude model for re-ranking. Default: `claude-haiku-4-5-20251001` |
| `CHROMA_DB_PATH` | No | Path to ChromaDB storage. Default: `./chroma_db` |
| `CHUNK_SIZE` | No | Target chunk size in characters. Default: `500` |
| `CHUNK_OVERLAP` | No | Overlap between chunks in characters. Default: `50` |
| `LOG_LEVEL` | No | Logging verbosity. Default: `INFO` |

## Data Models (`src/models.py`)

```python
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class ChunkMetadata(BaseModel):
    source: str                      # Original filename
    chunk_index: int                 # Position within the document
    total_chunks: int                # Total chunks from this document
    page_number: Optional[int] = None  # PDF page number, if applicable
    created_at: datetime = Field(default_factory=datetime.utcnow)

class IngestRequest(BaseModel):
    chunk_size: int = 500
    chunk_overlap: int = 50

class IngestResponse(BaseModel):
    filename: str
    file_type: str
    chunks_created: int
    total_characters: int
    status: str                      # "success" or "error"
    error: Optional[str] = None

class Citation(BaseModel):
    source: str                      # Document filename
    text: str                        # The chunk text used
    relevance_score: float           # Similarity score (0-1)
    chunk_index: int

class QueryRequest(BaseModel):
    question: str
    n_results: int = Field(default=5, ge=1, le=20)
    use_reranking: bool = False
    filter_sources: Optional[list[str]] = None  # Optional: limit to specific documents

class QueryResponse(BaseModel):
    answer: str
    citations: list[Citation]
    tokens_used: int
    model: str
    retrieval_time_ms: float
    generation_time_ms: float

class DocumentInfo(BaseModel):
    filename: str
    file_type: str
    chunk_count: int
    ingested_at: datetime

class DocumentListResponse(BaseModel):
    documents: list[DocumentInfo]
    total_chunks: int
```

## Module Specifications

### `src/config.py`

**Purpose:** Centralized configuration loaded from environment variables.

```python
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    anthropic_api_key: str
    openai_api_key: str
    embedding_model: str = "text-embedding-3-small"
    generation_model: str = "claude-sonnet-4-20250514"
    rerank_model: str = "claude-haiku-4-5-20251001"
    chroma_db_path: str = "./chroma_db"
    chunk_size: int = 500
    chunk_overlap: int = 50
    collection_name: str = "knowledge_base"
    
    class Config:
        env_file = ".env"
```

---

### `src/extractors.py`

**Purpose:** Extract plain text from various document formats.

**Functions:**

| Function | Input | Output | Description |
|---|---|---|---|
| `extract_text(file_path: str)` | File path | `str` | Main entry point. Detects file type and delegates. |
| `extract_pdf(file_path: str)` | PDF path | `str` | Extracts text from all pages. Returns pages joined by double newlines. |
| `extract_markdown(file_path: str)` | MD path | `str` | Strips YAML frontmatter, returns content. |
| `extract_plain_text(file_path: str)` | TXT path | `str` | Reads file as UTF-8 text. |
| `detect_file_type(file_path: str)` | File path | `str` | Returns normalized type: "pdf", "markdown", "text", "json". |

**Supported file types:** `.pdf`, `.md`, `.markdown`, `.txt`, `.json`

**Edge cases:**
- Empty PDF pages → skip, don't include blank strings
- PDF with images only (no extractable text) → return empty string with warning log
- Files with BOM (byte order mark) → handle gracefully
- Non-UTF-8 text files → attempt UTF-8, fall back to latin-1

---

### `src/chunker.py`

**Purpose:** Split extracted text into chunks suitable for embedding.

**Functions:**

| Function | Input | Output | Description |
|---|---|---|---|
| `chunk_text(text: str, chunk_size: int, chunk_overlap: int)` | Raw text + config | `list[str]` | Splits text using RecursiveCharacterTextSplitter. |
| `chunk_document(text: str, source: str, chunk_size: int, chunk_overlap: int)` | Text + metadata | `list[dict]` | Returns chunks with metadata (source, index, total). |

**Each chunk dict:**
```python
{
    "text": "The chunk content...",
    "source": "rewards-guide.md",
    "chunk_index": 0,
    "total_chunks": 12
}
```

**Edge cases:**
- Empty text → return empty list
- Text shorter than chunk_size → return as single chunk
- Very long documents (>100 pages) → process normally, log chunk count

---

### `src/embeddings.py`

**Purpose:** Generate embeddings using OpenAI's API.

**Functions:**

| Function | Input | Output | Description |
|---|---|---|---|
| `embed_texts(texts: list[str])` | List of strings | `list[list[float]]` | Batch embed. Handles batching for large lists (max 2048 per API call). |
| `embed_query(text: str)` | Single string | `list[float]` | Convenience wrapper for a single query embedding. |

**Behavior:**
- Initialize OpenAI client once at module level
- Batch requests in groups of 2048 (OpenAI limit)
- Retry on rate limit (429) with exponential backoff (3 retries)
- Log token usage from API response for cost tracking

---

### `src/vector_store.py`

**Purpose:** Manage ChromaDB collections and document storage/retrieval.

**Functions:**

| Function | Input | Output | Description |
|---|---|---|---|
| `get_collection()` | None | `Collection` | Get or create the default collection. |
| `add_chunks(chunks: list[dict], embeddings: list[list[float]])` | Chunks + embeddings | `None` | Store chunks with their embeddings and metadata. |
| `search(query_embedding: list[float], n_results: int, filter_sources: list[str] | None)` | Query vector + config | `list[dict]` | Cosine similarity search. Returns documents with scores and metadata. |
| `delete_by_source(source: str)` | Filename | `int` | Delete all chunks from a specific document. Returns count deleted. |
| `list_sources()` | None | `list[dict]` | List all unique document sources with chunk counts. |
| `get_collection_stats()` | None | `dict` | Total documents, total chunks, collection size. |

**ID scheme:** `{source}_{chunk_index}` (e.g., `rewards-guide.md_0`)

**Search result format:**
```python
{
    "text": "chunk content",
    "source": "rewards-guide.md",
    "chunk_index": 3,
    "distance": 0.1234,           # Raw cosine distance
    "relevance_score": 0.8766     # 1 - distance
}
```

---

### `src/retriever.py`

**Purpose:** Retrieve relevant chunks, optionally re-rank them.

**Functions:**

| Function | Input | Output | Description |
|---|---|---|---|
| `retrieve(query: str, n_results: int, filter_sources: list[str] | None)` | Query + config | `list[dict]` | Embed query → vector search → return ranked results. |
| `retrieve_and_rerank(query: str, n_results: int, top_k: int)` | Query + config | `list[dict]` | Retrieve more results, then re-rank with LLM to get top_k. |
| `rerank(query: str, chunks: list[dict], top_k: int)` | Query + chunks | `list[dict]` | LLM-based re-ranking using Claude Haiku. |

**Re-ranking behavior:**
- Retrieve `n_results * 2` candidates from vector search
- Send to Claude Haiku with a scoring prompt
- Parse JSON response, attach rerank_score to each chunk
- Sort by rerank_score descending, return top_k
- If re-ranking fails (parse error, API error), fall back to original vector search order

---

### `src/prompts.py`

**Purpose:** All prompt templates. No prompt text in other modules.

**Constants/Functions:**

| Name | Type | Description |
|---|---|---|
| `RAG_SYSTEM_PROMPT` | `str` | System prompt for answer generation with citation rules. |
| `build_rag_prompt(query: str, chunks: list[dict])` | `function` | Formats context + question into the user message. |
| `RERANK_SYSTEM_PROMPT` | `str` | System prompt for the re-ranking scorer. |
| `build_rerank_prompt(query: str, chunks: list[dict])` | `function` | Formats chunks for relevance scoring. |

---

### `src/generator.py`

**Purpose:** Generate answers using Anthropic Claude API.

**Functions:**

| Function | Input | Output | Description |
|---|---|---|---|
| `generate_answer(query: str, context_chunks: list[dict])` | Query + context | `dict` | Generate answer with citations. Returns `{"answer": str, "tokens_used": int, "model": str}`. |
| `generate_answer_streaming(query: str, context_chunks: list[dict])` | Query + context | `AsyncGenerator` | Stream answer tokens for real-time frontend display. |

**Behavior:**
- Use `RAG_SYSTEM_PROMPT` from prompts.py
- Track input_tokens and output_tokens from response
- Handle API errors: rate limit (retry), auth (exit), server error (retry once)

---

### `src/rag.py`

**Purpose:** Orchestrate the full pipeline.

**Functions:**

| Function | Input | Output | Description |
|---|---|---|---|
| `ingest_document(file_path: str, chunk_size: int, chunk_overlap: int)` | File path + config | `IngestResponse` | Extract → chunk → embed → store. Full ingestion pipeline. |
| `query(question: str, n_results: int, use_reranking: bool, filter_sources: list[str] | None)` | Question + config | `QueryResponse` | Retrieve → (rerank) → generate. Full query pipeline. |

---

### `src/main.py`

**Purpose:** FastAPI application with REST endpoints.

**Endpoints:**

| Method | Path | Description |
|---|---|---|
| `POST` | `/api/ingest` | Upload a file and ingest it into the knowledge base |
| `POST` | `/api/query` | Ask a question, get an answer with citations |
| `GET` | `/api/documents` | List all ingested documents with chunk counts |
| `DELETE` | `/api/documents/{filename}` | Remove a document and all its chunks |
| `GET` | `/api/health` | Health check endpoint |
| `GET` | `/` | Serve the frontend HTML |

**Startup:** Initialize ChromaDB client, verify API keys are set.

---

### `frontend/index.html`

**Purpose:** Simple single-page chat interface.

**Features:**
- File upload drop zone (drag-and-drop or click) for document ingestion
- Chat input with send button
- Chat history display with user questions and AI answers
- Citations displayed below each answer (source name, relevance score, expandable chunk text)
- Sidebar listing ingested documents with delete buttons
- Loading states during ingestion and query processing
- Error display for failed operations

**Implementation:** Single HTML file with inline CSS and JavaScript. No framework required. Use `fetch()` for API calls.

---

### `scripts/ingest.py`

**Purpose:** CLI script for bulk document ingestion.

**Usage:**
```bash
# Ingest all files in a directory
python scripts/ingest.py documents/

# Ingest a single file
python scripts/ingest.py documents/rewards-guide.md

# Custom chunk settings
python scripts/ingest.py documents/ --chunk-size 800 --chunk-overlap 100
```

---

## Testing

### `test_extractors.py`
- Extract text from a sample PDF → returns non-empty string
- Extract text from a Markdown file with frontmatter → returns content without frontmatter
- Extract text from plain text → returns file contents
- Unsupported file type → raises ValueError
- Empty PDF → returns empty string

### `test_chunker.py`
- Chunk a short text → returns single chunk
- Chunk a long text → returns multiple chunks of correct size
- Chunks overlap correctly (last N chars of chunk N match first N chars of chunk N+1)
- Empty text → returns empty list
- Chunk metadata includes correct source and index

### `test_vector_store.py`
- Add chunks → retrievable by search
- Delete by source → chunks no longer returned
- List sources → returns correct filenames and counts
- Search with filter → returns only matching sources

### `test_retriever.py`
- Mock embedding API + ChromaDB
- Retrieve returns correctly formatted results with scores
- Re-rank reorders results based on LLM scoring
- Re-rank fallback on parse error returns original order

### `test_rag.py`
- Mock all external APIs
- Full ingest pipeline produces correct IngestResponse
- Full query pipeline produces correct QueryResponse with citations
- Query with no relevant results returns appropriate "I don't know" answer

---

## Error Handling

| Error | Behavior |
|---|---|
| Missing API keys | Print clear message at startup and exit |
| Unsupported file type | Return 400 with supported types list |
| Empty document (no extractable text) | Return IngestResponse with status "error" and message |
| OpenAI rate limit (embeddings) | Retry 3x with exponential backoff |
| Anthropic rate limit (generation) | Retry 3x with exponential backoff |
| ChromaDB corruption | Log error, attempt collection recreation |
| Re-rank JSON parse failure | Fall back to vector search order, log warning |
| File too large (>50MB) | Return 413 with size limit message |

---

## Sample Document (`documents/sample-rewards-guide.md`)

Create a realistic rewards program guide (~2000 words) covering:
- Program overview and membership tiers (Standard, Gold, Platinum)
- Earning rules (base rate, bonus events, partner purchases, referrals)
- Redemption options (gift cards, travel, merchandise, statement credits)
- Point expiration and account inactivity policies
- Tier qualification and benefits per tier
- FAQ section with common questions

---

## Stretch Goals (Post-MVP)

- [ ] **Conversation memory:** Store chat history per session, include in generation context
- [ ] **Hybrid search:** Combine ChromaDB vector search with BM25 keyword search
- [ ] **Streaming responses:** SSE endpoint for real-time answer streaming to frontend
- [ ] **Metadata filtering:** Filter retrieval by document source, date range, or tags
- [ ] **Chunk visualization:** Debug endpoint showing which chunks were retrieved and scored
- [ ] **Multiple collections:** Support separate knowledge bases with different documents
- [ ] **Document versioning:** Re-ingest updated documents, track versions
- [ ] **Export:** Download conversation history as Markdown or PDF
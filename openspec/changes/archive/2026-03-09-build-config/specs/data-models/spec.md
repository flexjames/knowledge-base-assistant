## ADDED Requirements

### Requirement: ChunkMetadata model represents stored vector metadata
The system SHALL provide a `ChunkMetadata` Pydantic v2 model in `src/models.py` with fields: `source` (str), `chunk_index` (int), `text` (str).

#### Scenario: Valid chunk metadata instantiation
- **WHEN** `ChunkMetadata(source="doc.pdf", chunk_index=0, text="some text")` is called
- **THEN** the model instantiates without error and all fields are accessible

### Requirement: Citation model represents a source reference in a query response
The system SHALL provide a `Citation` Pydantic v2 model with fields: `source` (str), `chunk_index` (int), `text` (str).

#### Scenario: Valid citation instantiation
- **WHEN** `Citation(source="doc.pdf", chunk_index=2, text="relevant passage")` is called
- **THEN** the model instantiates without error

### Requirement: IngestResponse model represents the result of a document ingestion
The system SHALL provide an `IngestResponse` Pydantic v2 model with fields: `filename` (str), `chunks_added` (int), `message` (str).

#### Scenario: Valid ingest response instantiation
- **WHEN** `IngestResponse(filename="doc.pdf", chunks_added=12, message="OK")` is called
- **THEN** the model instantiates without error

### Requirement: QueryRequest model represents an incoming query
The system SHALL provide a `QueryRequest` Pydantic v2 model with fields: `question` (str), `top_k` (int, default 5), `rerank` (bool, default True).

#### Scenario: Query request with defaults
- **WHEN** `QueryRequest(question="What is X?")` is called
- **THEN** `top_k` equals `5` and `rerank` equals `True`

#### Scenario: Query request with overrides
- **WHEN** `QueryRequest(question="What is X?", top_k=3, rerank=False)` is called
- **THEN** `top_k` equals `3` and `rerank` equals `False`

### Requirement: QueryResponse model represents a generated answer with citations
The system SHALL provide a `QueryResponse` Pydantic v2 model with fields: `answer` (str), `citations` (list[Citation]), `tokens_used` (int).

#### Scenario: Valid query response instantiation
- **WHEN** `QueryResponse(answer="X is Y", citations=[], tokens_used=120)` is called
- **THEN** the model instantiates without error

### Requirement: DocumentInfo model represents a document in the knowledge base
The system SHALL provide a `DocumentInfo` Pydantic v2 model with fields: `filename` (str), `chunk_count` (int).

#### Scenario: Valid document info instantiation
- **WHEN** `DocumentInfo(filename="doc.pdf", chunk_count=8)` is called
- **THEN** the model instantiates without error

### Requirement: DocumentListResponse model represents the full document listing
The system SHALL provide a `DocumentListResponse` Pydantic v2 model with fields: `documents` (list[DocumentInfo]), `total` (int).

#### Scenario: Valid document list response instantiation
- **WHEN** `DocumentListResponse(documents=[], total=0)` is called
- **THEN** the model instantiates without error

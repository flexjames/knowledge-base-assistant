from pydantic import BaseModel


class ChunkMetadata(BaseModel):
    source: str
    chunk_index: int
    text: str


class Citation(BaseModel):
    source: str
    chunk_index: int
    text: str


class IngestResponse(BaseModel):
    filename: str
    chunks_added: int
    message: str


class QueryRequest(BaseModel):
    question: str
    top_k: int = 5
    rerank: bool = True


class QueryResponse(BaseModel):
    answer: str
    citations: list[Citation]
    tokens_used: int


class DocumentInfo(BaseModel):
    filename: str
    chunk_count: int


class DocumentListResponse(BaseModel):
    documents: list[DocumentInfo]
    total: int

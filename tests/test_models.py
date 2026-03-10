from src.models import (
    ChunkMetadata,
    Citation,
    IngestResponse,
    QueryRequest,
    QueryResponse,
    DocumentInfo,
    DocumentListResponse,
)


def test_chunk_metadata():
    m = ChunkMetadata(source="doc.pdf", chunk_index=0, text="some text")
    assert m.source == "doc.pdf"
    assert m.chunk_index == 0
    assert m.text == "some text"


def test_citation():
    c = Citation(source="doc.pdf", chunk_index=2, text="relevant passage")
    assert c.source == "doc.pdf"
    assert c.chunk_index == 2
    assert c.text == "relevant passage"


def test_ingest_response():
    r = IngestResponse(filename="doc.pdf", chunks_added=12, message="OK")
    assert r.filename == "doc.pdf"
    assert r.chunks_added == 12
    assert r.message == "OK"


def test_query_request_defaults():
    q = QueryRequest(question="What is X?")
    assert q.question == "What is X?"
    assert q.top_k == 5
    assert q.rerank is True


def test_query_request_overrides():
    q = QueryRequest(question="What is X?", top_k=3, rerank=False)
    assert q.top_k == 3
    assert q.rerank is False


def test_query_response():
    r = QueryResponse(answer="X is Y", citations=[], tokens_used=120)
    assert r.answer == "X is Y"
    assert r.citations == []
    assert r.tokens_used == 120


def test_query_response_with_citations():
    citation = Citation(source="doc.pdf", chunk_index=0, text="context")
    r = QueryResponse(answer="X is Y", citations=[citation], tokens_used=200)
    assert len(r.citations) == 1
    assert r.citations[0].source == "doc.pdf"


def test_document_info():
    d = DocumentInfo(filename="doc.pdf", chunk_count=8)
    assert d.filename == "doc.pdf"
    assert d.chunk_count == 8


def test_document_list_response():
    r = DocumentListResponse(documents=[], total=0)
    assert r.documents == []
    assert r.total == 0


def test_document_list_response_with_items():
    docs = [DocumentInfo(filename="a.pdf", chunk_count=3)]
    r = DocumentListResponse(documents=docs, total=1)
    assert r.total == 1
    assert r.documents[0].filename == "a.pdf"

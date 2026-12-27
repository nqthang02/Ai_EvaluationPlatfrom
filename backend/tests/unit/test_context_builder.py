import uuid

from ai_engine.pipeline.context_builder import build_context_blocks, extract_citations, has_statement
from ai_engine.retrieval.vector_retriever import RetrievedChunk

TEXT = "Sao Thiên Vương có 28 vệ tinh. Sao Hải Vương ở xa nhất. Sao Hải Vương có 16 vệ tinh."
DOCUMENT = uuid.uuid4()


def _chunk(index, start, end, *, document=DOCUMENT, text=TEXT):
    return RetrievedChunk(0, uuid.uuid4(), document, "h", "a.txt", None, index, start, end, text[start:end], 0.9)


def test_neighbouring_chunks_follow_document_order_without_repeating_the_overlap():
    middle, end = TEXT.index("Sao Hải Vương ở"), TEXT.index("Sao Hải Vương có")
    later, earlier = _chunk(1, middle, len(TEXT)), _chunk(0, 0, end)

    blocks = build_context_blocks([later, earlier])

    assert [b.number for b in blocks] == [2, 1]
    assert " ".join(b.text.strip() for b in blocks) == TEXT


def test_numbers_keep_pointing_at_the_retrieved_chunk():
    chunks = [_chunk(1, 31, len(TEXT)), _chunk(0, 0, 56)]
    build_context_blocks(chunks)

    assert [c.chunk for c in extract_citations("16 vệ tinh [1].", chunks)] == [chunks[0]]


def test_unrelated_chunks_stay_in_rank_order_and_every_chunk_appears_once():
    other = uuid.uuid4()
    chunks = [_chunk(5, 0, 10), _chunk(1, 0, 20, document=other), _chunk(9, 30, 40), _chunk(0, 0, 5, document=other), _chunk(6, 10, 20)]

    assert [b.number for b in build_context_blocks(chunks)] == [1, 5, 4, 2, 3]


def test_chunk_fully_covered_by_the_previous_one_is_not_emptied():
    blocks = build_context_blocks([_chunk(0, 0, 60), _chunk(1, 40, 60)])

    assert all(b.text for b in blocks)


def test_no_chunks_give_no_blocks():
    assert build_context_blocks([]) == []


def test_has_statement_ignores_citation_marks_only():
    assert not has_statement(" [1][3]. ")
    assert has_statement("16 [1]") and has_statement("[Tàu Deep Impact]")

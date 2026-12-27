"""Biến các chunk truy xuất được thành khối ngữ cảnh đánh số cho prompt, và đọc lại trích dẫn [n] từ câu trả lời."""

import re
from collections.abc import Sequence

from ai_engine.generation.prompt_templates import ContextBlock
from ai_engine.pipeline.rag_result import Citation
from ai_engine.retrieval.vector_retriever import RetrievedChunk

_CITATION = re.compile(r"\[(\d+)\]")


# Ghi vào bản chụp môi trường của mỗi lượt chạy, vì cách sắp xếp ngữ cảnh ảnh hưởng tới câu trả lời.
CONTEXT_LAYOUT = "document-order-without-overlap"


def build_context_blocks(chunks: Sequence[RetrievedChunk]) -> list[ContextBlock]:
    """Khối ngữ cảnh cho prompt. `number` luôn là thứ hạng truy xuất, nên trích dẫn [n] trỏ đúng chunk thứ n.

    Các chunk liền nhau của cùng tài liệu được đặt cạnh nhau theo thứ tự bài gốc và bỏ phần chồng lặp lại. Nếu để theo
    thứ hạng, một chunk có thể dừng ngay trước con số cần tìm và model lấy nhầm con số của đối tượng đứng gần đó.
    """
    numbers = {(chunk.document_id, chunk.chunk_index): number for number, chunk in enumerate(chunks, start=1)}
    blocks: list[ContextBlock] = []
    placed: set[int] = set()
    for chunk in chunks:
        document_id, index = chunk.document_id, chunk.chunk_index
        if numbers[document_id, index] in placed:
            continue
        while (document_id, index - 1) in numbers:
            index -= 1
        previous: RetrievedChunk | None = None
        while (number := numbers.get((document_id, index))) is not None:
            current = chunks[number - 1]
            blocks.append(ContextBlock(number, current.filename, current.page_number, _text_after(previous, current)))
            placed.add(number)
            previous, index = current, index + 1
    return blocks


def _text_after(previous: RetrievedChunk | None, current: RetrievedChunk) -> str:
    overlap = max(0, previous.char_end - current.char_start) if previous else 0
    # Chunk cuối nằm trọn trong chunk trước thì giữ nguyên, để số trích dẫn của nó không trỏ vào khối rỗng.
    return current.content[overlap:].lstrip() or current.content


def cited_numbers(answer: str, source_count: int) -> list[int]:
    """Các số [n] hợp lệ trong câu trả lời, theo thứ tự xuất hiện lần đầu. Số ngoài phạm vi bị bỏ (LLM bịa nguồn)."""
    seen: list[int] = []
    for match in _CITATION.finditer(answer):
        number = int(match.group(1))
        if 1 <= number <= source_count and number not in seen:
            seen.append(number)
    return seen


def has_statement(answer: str) -> bool:
    """Câu trả lời có nội dung ngoài số trích dẫn không. Model nhỏ đôi khi chỉ trả về "[1][3]"."""
    return re.search(r"\w", _CITATION.sub(" ", answer)) is not None


def extract_citations(answer: str, chunks: Sequence[RetrievedChunk]) -> list[Citation]:
    return [Citation(number=number, chunk=chunks[number - 1]) for number in cited_numbers(answer, len(chunks))]

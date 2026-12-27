"""Truy xuất lai: trộn thứ hạng vector và thứ hạng từ khóa (BM25) bằng Reciprocal Rank Fusion.

RRF chỉ dùng THỨ HẠNG nên không phải quy đổi cosine và điểm BM25 về cùng thang đo.

Quyền: mọi chunk đều lấy qua `ranked_by_similarity`, đã lọc user ngay trong SQL. Thống kê BM25 (idf, độ dài trung bình)
cũng chỉ tính trên các chunk đó, nên tài liệu của người khác không ảnh hưởng tới thứ hạng.

Giới hạn: mỗi câu hỏi đọc toàn bộ chunk trong phạm vi rồi tính BM25 trong bộ nhớ. Hợp với quy mô vài nghìn chunk mỗi
user; lớn hơn thì cần chỉ mục full-text trong PostgreSQL.
"""

from collections import defaultdict
from collections.abc import Sequence
from dataclasses import replace

from sqlalchemy.orm import Session

from ai_engine.retrieval.bm25_index import Bm25Index
from ai_engine.retrieval.metadata_filters import RetrievalScope
from ai_engine.retrieval.vector_retriever import RetrievedChunk, ranked_by_similarity

# Giá trị trong bài báo gốc về RRF (Cormack và cộng sự, 2009), không tinh chỉnh trên dataset của dự án.
RRF_CONSTANT = 60
# Mỗi cách xếp hạng chỉ góp các ứng viên đứng đầu.
CANDIDATES_PER_RANKING = 50


def fuse_rankings(*rankings: Sequence[int]) -> list[int]:
    fused: dict[int, float] = defaultdict(float)
    for order in rankings:
        for rank, index in enumerate(order[:CANDIDATES_PER_RANKING], start=1):
            fused[index] += 1 / (RRF_CONSTANT + rank)
    return sorted(fused, key=lambda index: (-fused[index], index))


def retrieve_hybrid(
    session: Session, query: str, query_vector: Sequence[float], scope: RetrievalScope, *, top_k: int
) -> list[RetrievedChunk]:
    """Trả Top-K theo thứ hạng đã trộn. `score` vẫn là cosine, nên không nhất thiết giảm dần theo `rank`."""
    if top_k < 1:
        raise ValueError("top_k phải ít nhất là 1")
    chunks = ranked_by_similarity(session, query_vector, scope, limit=None)
    by_words = Bm25Index([chunk.content for chunk in chunks]).ranking(query)
    order = fuse_rankings(range(len(chunks)), by_words)[:top_k]
    return [replace(chunks[index], rank=rank) for rank, index in enumerate(order, start=1)]

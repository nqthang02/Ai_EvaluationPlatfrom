"""So sánh cách chia chunk và cách truy xuất trên một dataset, chỉ đo tầng truy xuất (không gọi LLM, không đụng database).

    PYTHONPATH=. python scripts/compare_retrieval.py \\
        --documents evaluation/datasets/corpus/solar-system --dataset evaluation/datasets/solar_system_cases.json

Dùng đúng parser, chunker, embedder và metric của sản phẩm, nên số đo so được với lượt đánh giá thật. Chạy trong vài phút,
hợp để sàng lọc ý tưởng trước khi chạy benchmark đầy đủ với LLM.

Ba cách truy xuất:
- vector: cosine trên embedding (mặc định của sản phẩm);
- lexical: BM25 trên từ, bắt tốt con số và tên riêng;
- hybrid: trộn hai bảng xếp hạng bằng Reciprocal Rank Fusion (tùy chọn `retrieval_mode=hybrid` của sản phẩm).
"""

import argparse
import hashlib
import itertools
from pathlib import Path

from ai_engine.embeddings.local_embedder import LocalEmbedder
from ai_engine.ingestion.ingestion_pipeline import ingest
from ai_engine.retrieval.bm25_index import Bm25Index
from ai_engine.retrieval.hybrid_retriever import fuse_rankings
from evaluation.datasets.dataset_loader import load_test_cases
from evaluation.datasets.reference_locator import ChunkSpan, locate_quote
from evaluation.metrics.retrieval.mrr import reciprocal_rank
from evaluation.metrics.retrieval.ndcg_at_k import ndcg_at_k
from evaluation.metrics.retrieval.recall_at_k import recall_at_k
from evaluation.metrics.retrieval.relevance import Span, label_relevance

CONTENT_TYPES = {
    ".txt": "text/plain",
    ".pdf": "application/pdf",
    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
}


def cosine_ranking(query: list[float], embeddings: list[list[float]]) -> list[int]:
    scores = [sum(a * b for a, b in zip(query, embedding)) for embedding in embeddings]
    return sorted(range(len(scores)), key=lambda i: (-scores[i], i))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--documents", required=True, type=Path, nargs="+")
    parser.add_argument("--dataset", required=True, type=Path)
    parser.add_argument("--chunk-sizes", type=int, nargs="+", default=[250, 150, 100])
    parser.add_argument("--top-k", type=int, default=5)
    parser.add_argument("--show-misses", action="store_true")
    args = parser.parse_args()

    embedder = LocalEmbedder()
    paths = [p for folder in args.documents for p in sorted(folder.iterdir()) if p.suffix.lower() in CONTENT_TYPES]
    cases, errors = load_test_cases(args.dataset.name, args.dataset.read_bytes())
    if errors:
        raise SystemExit(f"Dataset có {len(errors)} lỗi, ví dụ dòng {errors[0].row}: {errors[0].issue}")
    cases = [case for case in cases if case.references]
    queries = [embedder.embed_query(case.question) for case in cases]
    print(f"{len(paths)} tài liệu, {len(cases)} câu có đáp án, top_k={args.top_k}")
    print(f"{'chunk':>9} {'truy xuất':<9} {'Recall':>7} {'MRR':>7} {'NDCG':>7} {'trượt hẳn':>10}")

    for size in args.chunk_sizes:
        overlap = size // 5
        chunks, spans_by_file = [], {}
        for path in paths:
            content = path.read_bytes()
            ingested = ingest(content, CONTENT_TYPES[path.suffix.lower()], chunk_size=size, chunk_overlap=overlap, embedder=embedder)
            digest = hashlib.sha256(content).hexdigest()
            spans_by_file[path.name] = (digest, [ChunkSpan(c.chunk.char_start, c.chunk.char_end, c.chunk.content) for c in ingested.chunks])
            chunks += [(Span(digest, c.chunk.char_start, c.chunk.char_end), c.chunk.content, c.embedding) for c in ingested.chunks]
        lexical = Bm25Index([text for _, text, _ in chunks])
        orders: dict[str, list[list[int]]] = {"vector": [], "lexical": [], "hybrid": []}
        for case, query in zip(cases, queries):
            by_vector = cosine_ranking(query, [embedding for _, _, embedding in chunks])
            by_words = lexical.ranking(case.question)
            orders["vector"].append(by_vector)
            orders["lexical"].append(by_words)
            orders["hybrid"].append(fuse_rankings(by_vector, by_words))
        for mode, per_case in orders.items():
            recall, mrr, ndcg, misses = [], [], [], []
            for case, order in zip(cases, per_case):
                references = []
                for reference in case.references:
                    digest, spans = spans_by_file[reference.filename]
                    start, end, _ = locate_quote(spans, reference.quote)
                    references.append(Span(digest, start, end, reference.fact))
                labels = label_relevance([chunks[i][0] for i in itertools.islice(order, args.top_k)], references)
                recall.append(recall_at_k(labels, args.top_k))
                mrr.append(reciprocal_rank(labels))
                ndcg.append(ndcg_at_k(labels, args.top_k))
                if recall[-1] == 0:
                    misses.append(case.question)
            count = len(cases)
            print(f"{size:>5}/{overlap:<3} {mode:<9} {sum(recall)/count:>7.3f} {sum(mrr)/count:>7.3f} {sum(ndcg)/count:>7.3f} {len(misses):>10}", flush=True)
            if args.show_misses:
                for question in misses:
                    print("      trượt:", question)


if __name__ == "__main__":
    main()

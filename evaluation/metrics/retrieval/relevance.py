"""Gán nhãn liên quan cho các chunk truy xuất được, so với reference contexts của test case.

Một chunk LIÊN QUAN khi thuộc đúng tài liệu (so bằng content hash) và khoảng ký tự của nó chồng lên khoảng của ít
nhất một reference. Vị trí ký tự của chunk và của reference cùng tính trên văn bản đã làm sạch của tài liệu, nên so
được với nhau dù chunk size thay đổi.

Nhiều reference có thể chứng minh CÙNG MỘT ý (ví dụ "29,5 ngày" được nhắc ở bốn đoạn). Khi đó chúng mang chung nhãn
`fact` và chỉ cần lấy được một đoạn là đủ; tính cả bốn là bắt buộc sẽ hạ Recall oan. Reference không có nhãn là một ý riêng.
"""

from collections.abc import Sequence
from dataclasses import dataclass


@dataclass(frozen=True)
class Span:
    document_hash: str
    start: int
    end: int
    # Chỉ dùng cho reference: nhãn của ý mà đoạn này chứng minh.
    fact: str | None = None

    def overlaps(self, other: "Span") -> bool:
        return self.document_hash == other.document_hash and self.start < other.end and other.start < self.end


@dataclass(frozen=True)
class RelevanceLabels:
    # relevant[i]: chunk ở hạng i + 1 có chồng lên reference nào không.
    relevant: list[bool]
    # covered[i]: tập chỉ số ý (nhóm reference cùng `fact`) mà chunk hạng i + 1 chứng minh.
    covered: list[frozenset[int]]
    # Số ý cần tìm, không phải số đoạn trích.
    reference_count: int


def label_relevance(retrieved: Sequence[Span], references: Sequence[Span]) -> RelevanceLabels:
    keys = [("fact", ref.fact) if ref.fact else ("reference", position) for position, ref in enumerate(references)]
    fact_index = {key: index for index, key in enumerate(dict.fromkeys(keys))}
    covered = [
        frozenset(fact_index[key] for key, ref in zip(keys, references) if chunk.overlaps(ref)) for chunk in retrieved
    ]
    return RelevanceLabels(relevant=[bool(c) for c in covered], covered=covered, reference_count=len(fact_index))

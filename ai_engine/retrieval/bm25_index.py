"""Xếp hạng văn bản theo từ khóa bằng BM25 (hàm thuần, không truy cập DB).

Bổ sung cho vector: embedding nắm ý nghĩa nhưng hay lẫn các đoạn cùng chủ đề, còn BM25 bắt đúng con số và tên riêng.
Tiếng Việt được tách theo âm tiết (khoảng trắng), không tách từ ghép, để không thêm thư viện.
"""

import math
import re
from collections import Counter
from collections.abc import Sequence

# Giá trị thông dụng trong tài liệu về BM25, không tinh chỉnh trên dataset của dự án.
K1, B = 1.2, 0.75
# Giữ số có dấu phân cách ("12.742", "5,97") thành một từ.
_WORD = re.compile(r"\w+(?:[.,]\d+)*")


def _words(text: str) -> list[str]:
    return _WORD.findall(text.lower())


class Bm25Index:
    def __init__(self, texts: Sequence[str]) -> None:
        self._terms = [Counter(_words(text)) for text in texts]
        self._lengths = [sum(terms.values()) for terms in self._terms]
        self._average_length = (sum(self._lengths) / len(self._lengths) if self._lengths else 0) or 1
        frequency = Counter(term for terms in self._terms for term in terms)
        self._idf = {term: math.log(1 + (len(texts) - n + 0.5) / (n + 0.5)) for term, n in frequency.items()}

    def ranking(self, query: str) -> list[int]:
        """Vị trí các văn bản theo điểm giảm dần. Văn bản không chứa từ nào của câu hỏi bị loại, không xếp cuối."""
        words = _words(query)
        scores = [self._score(words, terms, length) for terms, length in zip(self._terms, self._lengths)]
        return sorted((i for i, score in enumerate(scores) if score > 0), key=lambda i: (-scores[i], i))

    def _score(self, words: list[str], terms: Counter, length: int) -> float:
        saturation = K1 * (1 - B + B * length / self._average_length)
        return sum(self._idf[w] * terms[w] * (K1 + 1) / (terms[w] + saturation) for w in words if w in terms)

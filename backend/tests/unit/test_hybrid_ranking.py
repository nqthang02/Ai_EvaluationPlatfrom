from ai_engine.retrieval.bm25_index import Bm25Index
from ai_engine.retrieval.hybrid_retriever import CANDIDATES_PER_RANKING, fuse_rankings

TEXTS = [
    "Sao Mộc có đường kính 142.984 km và rất nhiều mặt trăng.",
    "Trái Đất có đường kính 12.742 km.",
    "Sao Hỏa có núi lửa Olympus Mons.",
]


def test_exact_number_and_proper_name_are_ranked_first():
    index = Bm25Index(TEXTS)
    assert index.ranking("12.742 là của hành tinh nào")[0] == 1
    assert index.ranking("olympus mons ở đâu")[0] == 2


def test_text_without_any_query_word_is_left_out_instead_of_ranked_last():
    assert Bm25Index(TEXTS).ranking("Olympus") == [2]
    assert Bm25Index(TEXTS).ranking("xyz") == []


def test_index_handles_no_text_and_text_without_words():
    assert Bm25Index([]).ranking("gì") == []
    assert Bm25Index(["...", "gì"]).ranking("gì") == [1]


def test_fusion_prefers_items_ranked_well_by_both():
    # 2 đứng thứ hai ở cả hai bảng, thắng các mục chỉ đứng đầu một bảng.
    assert fuse_rankings([0, 2, 1], [3, 2])[0] == 2


def test_fusion_keeps_the_only_ranking_when_the_other_is_empty():
    assert fuse_rankings([2, 0, 1], []) == [2, 0, 1]


def test_fusion_ignores_items_below_the_candidate_limit():
    assert len(fuse_rankings(range(CANDIDATES_PER_RANKING + 10))) == CANDIDATES_PER_RANKING

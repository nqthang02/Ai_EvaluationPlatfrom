"""Truy xuất lai phải giữ đúng ranh giới quyền như truy xuất vector (gate M4)."""

import pytest

from ai_engine.retrieval.hybrid_retriever import retrieve_hybrid
from ai_engine.retrieval.metadata_filters import RetrievalScope
from tests.integration.test_vector_retriever import EMBEDDER, SECRET, _document, _user

pytestmark = pytest.mark.integration


def _search(session, user, question, top_k=5, document_ids=None):
    return retrieve_hybrid(session, question, EMBEDDER.embed_query(question), RetrievalScope(user.id, document_ids), top_k=top_k)


def test_user_never_receives_another_users_chunks_even_on_exact_words(db_session):
    alice, bob = _user(db_session), _user(db_session)
    _document(db_session, alice, "Quy định nộp hồ sơ trong 30 ngày.")
    bobs = _document(db_session, bob, SECRET, filename="bi-mat.txt")

    results = _search(db_session, alice, SECRET, top_k=50)

    assert results and all(r.document_id != bobs.id for r in results)
    assert _search(db_session, alice, SECRET, document_ids=[bobs.id]) == []


def test_other_users_documents_do_not_change_the_ranking(db_session):
    alice, bob = _user(db_session), _user(db_session)
    for text in ("phí nộp hồ sơ là 50.000 đồng", "hồ sơ nộp trong 30 ngày", "lịch nghỉ lễ của cơ quan"):
        _document(db_session, alice, text)
    before = _search(db_session, alice, "phí hồ sơ")

    for _ in range(5):
        _document(db_session, bob, "phí phí phí hồ sơ")

    assert _search(db_session, alice, "phí hồ sơ") == before


def test_unready_and_unselected_documents_are_excluded(db_session):
    user = _user(db_session)
    _document(db_session, user, "mã hồ sơ XK-7781", status="processing")
    chosen = _document(db_session, user, "hướng dẫn chung")
    _document(db_session, user, "mã hồ sơ XK-7781 đã duyệt")

    results = _search(db_session, user, "XK-7781", document_ids=[chosen.id])

    assert [r.document_id for r in results] == [chosen.id]
    assert len(_search(db_session, user, "XK-7781")) == 2


def test_ranks_are_sequential_and_limited_to_top_k(db_session):
    user = _user(db_session)
    for i in range(4):
        _document(db_session, user, f"tài liệu số {i} về giấy phép")

    results = _search(db_session, user, "giấy phép số 2", top_k=3)

    assert [r.rank for r in results] == [1, 2, 3]
    assert "số 2" in results[0].content
    with pytest.raises(ValueError):
        _search(db_session, user, "giấy phép", top_k=0)


def test_user_with_no_documents_gets_nothing(db_session):
    assert _search(db_session, _user(db_session), "bất kỳ") == []

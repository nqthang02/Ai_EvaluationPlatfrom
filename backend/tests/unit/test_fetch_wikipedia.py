import pytest

from scripts.fetch_wikipedia import article_text, file_name, strip_page_numbers


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("hình cầutr.223 và nặng", "hình cầu và nặng"),
        ("29,5 ngày,tr.45", "29,5 ngày"),
        ("quỹ đạotr.12–14,20.", "quỹ đạo."),
        ("vị tr. 5 trong bảng", "vị tr. 5 trong bảng"),
    ],
)
def test_strip_page_numbers(raw, expected):
    assert strip_page_numbers(raw) == expected


def test_article_text_drops_back_matter_with_its_subsections():
    extract = (
        "Mở đầu.\n\n== Khí quyển ==\nCó gió.\n\n== Tham khảo ==\nSách A\n=== Đọc thêm ===\nSách B\n\n== Vệ tinh ==\nCó một vệ tinh."
    )

    assert article_text(extract) == "Mở đầu.\n\nKhí quyển\nCó gió.\n\nVệ tinh\nCó một vệ tinh."


def test_file_name_is_ascii():
    assert file_name("Sao Diêm Vương") == "sao-diem-vuong.txt"
    assert file_name("Trái Đất") == "trai-dat.txt"

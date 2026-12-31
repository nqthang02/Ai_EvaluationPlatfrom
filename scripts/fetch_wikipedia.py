"""Tải bài Wikipedia tiếng Việt thành file .txt cho corpus đánh giá, kèm nguồn và số phiên bản trong sources.json.

    python scripts/fetch_wikipedia.py --folder evaluation/datasets/corpus/planets "Sao Kim" "Sao Thổ"

Chỉ bỏ những phần không phải nội dung bài: các mục cuối trang (tham khảo, liên kết ngoài...) và ký hiệu số trang của chú
thích bị dính vào câu ("hình cầutr.223"), vì model dễ đọc nhầm số trang thành số liệu. Không sửa câu chữ.

Nội dung Wikipedia theo giấy phép CC BY-SA 4.0: giữ dòng ghi nguồn ở đầu mỗi file. API luôn trả phiên bản mới nhất, nên
chạy lại có thể ra nội dung khác; câu trích trong dataset cần được kiểm tra lại sau khi tải.
"""

import argparse
import json
import re
import time
import unicodedata
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://vi.wikipedia.org/w/api.php"
USER_AGENT = "rag-corpus-fetch/1.0 (python-urllib)"
BACK_MATTER = {
    "xem thêm", "tham khảo", "chú thích", "ghi chú", "đọc thêm", "liên kết ngoài", "danh mục tài liệu", "thư mục",
    "nguồn tham khảo", "ghi chú và tham khảo",
}

_HEADING = re.compile(r"^(={2,6})\s*(.*?)\s*\1\s*$")
_PAGE_NUMBER = re.compile(r",?tr\.\d+(?:[,–-]\d+)*")


def strip_page_numbers(text: str) -> str:
    return _PAGE_NUMBER.sub("", text)


def article_text(extract: str) -> str:
    """Bỏ mục cuối trang cùng các mục con của nó, và đổi tiêu đề dạng wiki thành dòng chữ thường."""
    lines: list[str] = []
    skipped_level: int | None = None
    for line in extract.splitlines():
        heading = _HEADING.match(line)
        if heading:
            level, title = len(heading.group(1)), heading.group(2)
            if skipped_level is not None and level > skipped_level:
                continue
            skipped_level = level if title.casefold() in BACK_MATTER else None
            line = title
        if skipped_level is None:
            lines.append(line)
    return re.sub(r"\n{3,}", "\n\n", strip_page_numbers("\n".join(lines))).strip()


def file_name(title: str) -> str:
    plain = unicodedata.normalize("NFD", title.casefold().replace("đ", "d"))
    plain = "".join(c for c in plain if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", "-", plain).strip("-") + ".txt"


def fetch(title: str) -> dict:
    query = urllib.parse.urlencode({
        "action": "query", "format": "json", "formatversion": 2, "redirects": 1, "titles": title,
        "prop": "extracts|revisions|info", "explaintext": 1, "exsectionformat": "wiki",
        "rvprop": "ids|timestamp", "inprop": "url",
    })
    request = urllib.request.Request(f"{API}?{query}", headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=30) as response:
        page = json.load(response)["query"]["pages"][0]
    if page.get("missing") or not page.get("extract"):
        raise SystemExit(f"Không có bài '{title}' trên Wikipedia tiếng Việt")
    return page


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--folder", required=True, type=Path)
    parser.add_argument("titles", nargs="+")
    args = parser.parse_args()

    args.folder.mkdir(parents=True, exist_ok=True)
    index = args.folder / "sources.json"
    sources = {s["file"]: s for s in json.loads(index.read_text(encoding="utf-8"))} if index.exists() else {}
    for title in args.titles:
        page = fetch(title)
        revision, text, name = page["revisions"][0], article_text(page["extract"]), file_name(page["title"])
        header = (
            f"Bài \"{page['title']}\" từ Wikipedia tiếng Việt ({page['fullurl']}), phiên bản {revision['revid']} "
            f"ngày {revision['timestamp'][:10]}. Giấy phép CC BY-SA 4.0. Đã bỏ mục tham khảo cuối trang và số trang chú thích."
        )
        (args.folder / name).write_text(f"{header}\n\n{text}\n", encoding="utf-8", newline="\n")
        sources[name] = {
            "title": page["title"], "url": page["fullurl"], "revision_id": revision["revid"],
            "revision_time": revision["timestamp"], "chars": len(text), "words": len(text.split()), "file": name,
        }
        print(f"{name}: phiên bản {revision['revid']}, {len(text.split())} từ")
        time.sleep(1)
    index.write_text(json.dumps(list(sources.values()), ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()

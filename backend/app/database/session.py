from collections.abc import Iterator
from functools import lru_cache

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session

from app.core.config import settings


@lru_cache
def get_engine() -> Engine:
    """Tạo engine ở lần dùng đầu (không tạo lúc import) để test không cần DB vẫn import được app."""
    return create_engine(
        settings.database_url,
        pool_pre_ping=True,
        # Báo lỗi sau 10 giây khi database không phản hồi, thay vì treo lâu.
        connect_args={"connect_timeout": 10},
    )


def get_session() -> Iterator[Session]:
    """Dependency của FastAPI: một session cho mỗi request, tự đóng khi xong.

    Luôn khai báo `Depends(get_session, scope="function")`. Mặc định của FastAPI chỉ đóng session sau khi tác vụ nền chạy
    xong, nên mỗi file đang xử lý hoặc lượt đánh giá đang chạy sẽ giữ một kết nối và làm cạn pool.
    """
    with Session(get_engine()) as session:
        yield session


def open_session() -> Session:
    """Session cho tác vụ nền (không gắn với request). Dùng trong `with open_session() as session:`."""
    return Session(get_engine())

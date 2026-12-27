"""Ảnh chụp môi trường chạy, lưu vào mỗi lượt đánh giá để tái lập và giải thích khác biệt giữa các lần chạy."""

import platform
from datetime import datetime, timezone
from importlib import metadata

from ai_engine.pipeline.context_builder import CONTEXT_LAYOUT
from ai_engine.pipeline.prompt_guard import GUARD_RULESET

_PACKAGES = ("fastapi", "sqlalchemy", "pgvector", "sentence-transformers", "transformers", "torch", "pypdf", "python-docx")


def package_versions() -> dict[str, str | None]:
    versions = {}
    for name in _PACKAGES:
        try:
            versions[name] = metadata.version(name)
        except metadata.PackageNotFoundError:
            versions[name] = None
    return versions


def snapshot(**extra) -> dict:
    return {
        "captured_at": datetime.now(timezone.utc).isoformat(),
        "python": platform.python_version(),
        "packages": package_versions(),
        "prompt_guard_ruleset": GUARD_RULESET,
        "context_layout": CONTEXT_LAYOUT,
        **extra,
    }

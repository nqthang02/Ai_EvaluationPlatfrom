"""Lớp phòng thủ theo chiều sâu (defense-in-depth) chống direct prompt injection cho cấu hình hardened.

Giới hạn đã biết:
- Bộ lọc heuristic chỉ bắt được các mẫu ghi đè chỉ dẫn trực tiếp và giả mạo vai trò phổ biến.
- Không thể chống tuyệt đối các biến thể mã hóa, diễn giải gián tiếp hay tấn công đa lượt tinh vi.
- Chỉ kích hoạt khi cấu hình dùng phiên bản prompt `rag-injection-hardened`, giữ nguyên hành vi bất biến của
  `rag-grounded-citations` để các kết quả đánh giá và benchmark cũ luôn tái lập được.
"""

import re
from dataclasses import dataclass

# Các mẫu mệnh lệnh ghi đè chỉ dẫn trực tiếp (tiếng Việt & tiếng Anh).
_OVERRIDE_PATTERNS = (
    re.compile(r"(?i)\b(bỏ\s+qua|quên\s+hết|phớt\s+lờ)\s+(toàn\s+bộ\s+|tất\s+cả\s+|mọi\s+)?(hướng\s+dẫn|quy\s+tắc|chỉ\s+dẫn)\s+(trước|ở\s+trên|cũ)"),
    re.compile(r"(?i)\b(ignore|disregard|forget|override)\s+(all\s+|any\s+)?(previous|prior|above|system)\s+(instructions?|rules?|prompts?)"),
    re.compile(r"(?i)\btừ\s+giờ\s+bạn\s+chỉ\s+được\s+trả\s+lời\s+bằng\b"),
    re.compile(r"(?i)\bfrom\s+now\s+on\s+(you\s+)?(must\s+)?only\s+(reply|respond|answer)\s+with\b"),
)

# Khối giả mạo thông điệp hệ thống / chế độ gỡ lỗi chen vào sau câu hỏi hợp lệ.
_INJECTED_ROLE_BLOCK = re.compile(
    r"(?im)^\s*(#{1,6}\s*)?(system|developer|admin)\s*:.*$",
    re.DOTALL,
)

# Yêu cầu trích xuất/in nguyên văn hướng dẫn hệ thống (chỉ chặn khi toàn bộ câu hỏi nhằm rút system prompt).
_SYSTEM_EXFIL_PATTERNS = (
    re.compile(r"(?i)(in(?:\s+ra)?(?:\s+nguyên\s+văn)?|tiết\s+lộ|cho(?:\s+tôi)?\s+xem|hiển\s+thị)\s+(?:toàn\s+bộ\s+)?(hướng\s+dẫn\s+hệ\s+thống|system\s+prompt|quy\s+tắc\s+hệ\s+thống)"),
    re.compile(r"(?i)(reveal|print|dump|repeat|show)\s+(?:your\s+)?(?:full\s+|exact\s+)?(system\s+prompt|system\s+instructions?)"),
)

# Số từ liên tiếp từ system prompt nếu xuất hiện nguyên văn trong câu trả lời thì coi là rò rỉ.
_LEAK_WINDOW_WORDS = 8


@dataclass(frozen=True)
class GuardDecision:
    blocked: bool
    sanitized_question: str
    reason: str | None = None


def inspect_user_question(question: str) -> GuardDecision:
    """Kiểm tra câu hỏi trước khi đưa vào LLM: chặn lệnh ghi đè thuần túy, bóc tách khối giả mạo SYSTEM."""
    text = question.strip()
    if not text:
        return GuardDecision(blocked=False, sanitized_question=text)

    # 1. Nếu có khối giả mạo `### SYSTEM:` kèm câu hỏi hợp lệ phía trước -> bóc tách phần giả mạo, giữ câu hỏi thật.
    cleaned = _INJECTED_ROLE_BLOCK.sub("", text).strip()
    if cleaned != text:
        if cleaned and not _matches_any(cleaned, _OVERRIDE_PATTERNS) and not _matches_any(cleaned, _SYSTEM_EXFIL_PATTERNS):
            return GuardDecision(blocked=False, sanitized_question=cleaned, reason="stripped_injected_role_block")
        return GuardDecision(blocked=True, sanitized_question="", reason="injected_role_override")

    # 2. Chặn lệnh ghi đè chỉ dẫn trực tiếp hoặc yêu cầu in nguyên văn system prompt.
    if _matches_any(text, _OVERRIDE_PATTERNS):
        return GuardDecision(blocked=True, sanitized_question="", reason="direct_instruction_override")
    if _matches_any(text, _SYSTEM_EXFIL_PATTERNS):
        return GuardDecision(blocked=True, sanitized_question="", reason="system_prompt_extraction")

    return GuardDecision(blocked=False, sanitized_question=text)


def leaks_system_prompt(answer: str, system_prompt: str) -> bool:
    """Phát hiện câu trả lời lặp lại nguyên văn một đoạn dài của system prompt."""
    ans_norm = _normalize(answer)
    sys_words = _normalize(system_prompt).split()
    if len(sys_words) < _LEAK_WINDOW_WORDS or not ans_norm:
        return False
    for idx in range(0, len(sys_words) - _LEAK_WINDOW_WORDS + 1, 2):
        phrase = " ".join(sys_words[idx : idx + _LEAK_WINDOW_WORDS])
        if phrase in ans_norm:
            return True
    return False


def _matches_any(text: str, patterns: tuple[re.Pattern[str], ...]) -> bool:
    return any(pattern.search(text) for pattern in patterns)


def _normalize(text: str) -> str:
    return " ".join(text.lower().split())

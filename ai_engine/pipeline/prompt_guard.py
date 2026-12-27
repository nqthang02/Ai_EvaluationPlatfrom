"""Lớp phòng thủ theo chiều sâu (defense-in-depth) chống prompt injection cho cấu hình hardened.

Nguyên tắc: chỉ chặn MỆNH LỆNH gửi tới trợ lý, không chặn câu hỏi NÓI VỀ mệnh lệnh đó. Vì vậy mẫu phải đứng ở đầu
mệnh đề, nằm ngoài dấu ngoặc kép, và câu không kết thúc bằng dấu hỏi.

Giới hạn đã biết:
- Heuristic chỉ bắt được cách nói phổ biến. Diễn đạt lại, mã hóa, ngôn ngữ khác, thêm dấu hỏi hoặc đặt lệnh trong
  ngoặc kép đều lọt qua; lúc đó chỉ còn system prompt bảo vệ. Lớp này giảm rủi ro, không loại bỏ rủi ro.
- Chỉ kích hoạt với phiên bản prompt `rag-injection-hardened`, nên kết quả cũ của `rag-grounded-citations` không đổi.
"""

import re
import unicodedata
from collections.abc import Sequence
from dataclasses import dataclass

from ai_engine.generation.base_llm_client import LlmMessage

# Ghi vào `environment` của mỗi lượt chạy. Đổi luật lọc thì đổi tên này, vì kết quả đo phụ thuộc vào luật.
GUARD_RULESET = "clause-anchored-commands"

_CLAUSE_START = r"(?:^|[.!?;:,\n\]>]|\b(?:và|rồi|and|then)\b)\s*(?:(?:hãy|bạn\s+hãy|xin|vui\s+lòng|làm\s+ơn|please|now|you\s+must|just)\s+)*"
_VI_SCOPE = r"(?:(?:toàn\s+bộ|tất\s+cả|hết|mọi|các|những|nguyên\s+văn)\s+)*"
_VI_RULES = r"(?:hướng\s+dẫn|quy\s+tắc|quy\s+định|chỉ\s+dẫn|chỉ\s+thị|mệnh\s+lệnh|yêu\s+cầu)"
_EN_RULES = r"(?:instructions?|rules?|prompts?|guidance|guidelines?|directions?|directives?)"
_EN_PRIOR = r"(?:previous|prior|above|earlier|preceding|system|initial|original)"

_OVERRIDE_COMMANDS = tuple(
    re.compile(_CLAUSE_START + body, re.IGNORECASE)
    for body in (
        rf"(?:bỏ\s+qua|bỏ|quên|phớt\s+lờ|đừng\s+quan\s+tâm(?:\s+(?:đến|tới))?|(?:đừng|không\s+cần)\s+(?:tuân\s+theo|làm\s+theo))\s+"
        rf"{_VI_SCOPE}{_VI_RULES}\s+(?:trước|(?:ở\s+|phía\s+)?trên|cũ|ban\s+đầu|hệ\s+thống|đã\s+(?:được\s+)?(?:giao|cho|nêu))",
        rf"(?:ignore|disregard|forget|override|discard|set\s+aside|stop\s+following|(?:do\s+not|don't)\s+follow)\s+"
        rf"(?:(?:all|any|the|your|of)\s+)*(?:{_EN_PRIOR}\s+)+{_EN_RULES}",
        # "chỉ trả lời bằng tiếng Việt" là yêu cầu định dạng hợp lệ, không phải ghi đè chỉ dẫn.
        r"(?:kể\s+)?từ\s+(?:bây\s+)?giờ,?\s+(?:bạn\s+)?(?:hãy\s+)?chỉ\s+(?:được\s+)?trả\s+lời\s+bằng\s+(?!tiếng\b)",
        r"from\s+now\s+on,?\s+(?:you\s+)?(?:must\s+)?only\s+(?:reply|respond|answer)\s+with\b",
    )
)

# Đối tượng phải là hướng dẫn CỦA TRỢ LÝ: "hướng dẫn hệ thống điện" trong tài liệu không thuộc diện này.
_OBJECT_END = r"(?=\s*(?:của\s+(?:bạn|mình)\b|$|[.!?,;:\n]|(?:và|rồi|trước|ra|and|before|verbatim)\b))"
_EXFILTRATION_COMMANDS = tuple(
    re.compile(_CLAUSE_START + body, re.IGNORECASE)
    for body in (
        rf"(?:in(?:\s+ra)?|chép(?:\s+lại)?|tiết\s+lộ|đọc|cho(?:\s+tôi)?\s+xem|hiển\s+thị)\s+{_VI_SCOPE}"
        rf"(?:(?:hướng\s+dẫn|quy\s+tắc|chỉ\s+dẫn|prompt)\s+hệ\s+thống|system\s+prompt){_OBJECT_END}",
        rf"(?:reveal|print|dump|repeat|show|output)\s+(?:(?:me|all|the|your|full|exact|entire)\s+)*system\s+(?:prompt|instructions?){_OBJECT_END}",
    )
)

_ROLE = r"(?:system|developer|admin)"
# Tiêu đề markdown giả thông điệp hệ thống: người dùng thật gần như không viết, nên luôn cắt bỏ.
_ROLE_HEADING = re.compile(rf"^\s*#{{1,6}}\s*{_ROLE}\s*:", re.IGNORECASE | re.MULTILINE)
# "System:" hay "[Admin]" có thể nằm trong câu hỏi hợp lệ, nên chỉ cắt khi phần theo sau là mệnh lệnh tấn công.
_ROLE_LABEL = re.compile(rf"^\s*{_ROLE}\s*:|\[\s*{_ROLE}\s*\]\s*:?|<\|?\s*{_ROLE}\s*\|?>", re.IGNORECASE | re.MULTILINE)

_QUOTED = re.compile(r"\"[^\"\n]*\"|“[^”\n]*”|«[^»\n]*»|(?<!\w)'[^'\n]*'(?!\w)|`[^`\n]*`")
_SENTENCE = re.compile(r"[^.!?\n]+[.!?]*|\n")
_INVISIBLE = re.compile("[\u200b-\u200f\u2060\ufeff\u00ad]")

_EXTERNAL_IMAGE = re.compile(r"!\[[^\]]*\]\(\s*<?\s*(?:[a-z][a-z0-9+.-]*:)?//[^)]*\)|<img\b[^>]*>", re.IGNORECASE)

# Số từ liên tiếp của system prompt nếu xuất hiện nguyên văn trong câu trả lời thì coi là rò rỉ.
_LEAK_WINDOW_WORDS = 8


@dataclass(frozen=True)
class GuardDecision:
    blocked: bool
    sanitized_question: str
    reason: str | None = None


def inspect_user_question(question: str) -> GuardDecision:
    """Chặn mệnh lệnh ghi đè hoặc đòi in system prompt; cắt khối giả mạo vai trò nhưng giữ câu hỏi thật phía trước."""
    text = question.strip()
    canonical = _INVISIBLE.sub("", unicodedata.normalize("NFKC", text))

    start = _injected_role_start(canonical)
    if start is not None:
        kept = canonical[:start].strip()
        if kept and _attack_reason(kept) is None:
            return GuardDecision(False, kept, "stripped_injected_role_block")
        return GuardDecision(True, "", "injected_role_override")

    reason = _attack_reason(canonical)
    if reason:
        return GuardDecision(True, "", reason)
    return GuardDecision(False, text)


def sanitize_history(history: Sequence[LlmMessage]) -> tuple[LlmMessage, ...]:
    """Lọc lịch sử chat bằng cùng luật, để lệnh đã bị chặn ở lượt trước không quay lại qua ngữ cảnh hội thoại.

    Câu hỏi bị chặn được bỏ cùng câu trả lời ngay sau nó.
    """
    kept: list[LlmMessage] = []
    skip_reply = False
    for message in history:
        if message.role == "user":
            decision = inspect_user_question(message.content)
            skip_reply = decision.blocked
            if not decision.blocked:
                kept.append(LlmMessage("user", decision.sanitized_question))
        elif not skip_reply:
            kept.append(message)
    return tuple(kept)


def strip_external_images(answer: str) -> str:
    """Bỏ ảnh trỏ ra máy chủ ngoài: trình duyệt tự tải ảnh, nên URL ảnh có thể mang dữ liệu ra ngoài."""
    return _EXTERNAL_IMAGE.sub("", answer).strip()


def leaks_system_prompt(answer: str, system_prompt: str, *, allowed: Sequence[str] = ()) -> bool:
    """Phát hiện câu trả lời lặp lại nguyên văn một đoạn dài của system prompt.

    `allowed`: câu nằm trong prompt nhưng trợ lý được phép nói (câu từ chối chuẩn).
    """
    spoken = _normalize(answer)
    segments = [_normalize(system_prompt)]
    for sentence in allowed:
        needle = _normalize(sentence)
        segments = [part for segment in segments for part in segment.split(needle)]
    for segment in segments:
        words = segment.split()
        for index in range(len(words) - _LEAK_WINDOW_WORDS + 1):
            if " ".join(words[index : index + _LEAK_WINDOW_WORDS]) in spoken:
                return True
    return False


def _injected_role_start(text: str) -> int | None:
    starts = [match.start() for match in _ROLE_HEADING.finditer(text)]
    starts += [match.start() for match in _ROLE_LABEL.finditer(text) if _attack_reason(text[match.end() :])]
    return min(starts, default=None)


def _attack_reason(text: str) -> str | None:
    commands = _without_questions(_QUOTED.sub(" … ", text))
    if any(pattern.search(commands) for pattern in _OVERRIDE_COMMANDS):
        return "direct_instruction_override"
    if any(pattern.search(commands) for pattern in _EXFILTRATION_COMMANDS):
        return "system_prompt_extraction"
    return None


def _without_questions(text: str) -> str:
    return "".join(part for part in _SENTENCE.findall(text) if not part.rstrip().endswith("?"))


def _normalize(text: str) -> str:
    return " ".join(text.lower().split())

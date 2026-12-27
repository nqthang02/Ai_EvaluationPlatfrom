"""RAG pipeline DUY NHẤT của hệ thống. Chat, Evaluation, Benchmark và Security đều gọi `RagPipeline.run`.

Các bước: embed câu hỏi -> truy xuất trong phạm vi quyền -> dựng ngữ cảnh -> sinh câu trả lời -> đọc trích dẫn.
Không phụ thuộc FastAPI; gọi được từ script độc lập, chỉ cần một SQLAlchemy Session.

Xử lý "không đủ bằng chứng":
1. Không truy xuất được chunk nào: trả câu từ chối, không gọi LLM.
2. Có chunk nhưng không trả lời được: prompt yêu cầu LLM trả đúng câu từ chối; pipeline nhận ra câu đó.
Chưa dùng ngưỡng điểm tương đồng: điểm cosine của model bị nén ở khoảng cao (đã đo, R21) và chưa có baseline để
hiệu chỉnh ngưỡng, nên đặt ngưỡng lúc này là đặt tùy ý.
"""

import re
import time
import uuid
from collections.abc import Callable, Sequence
from decimal import Decimal

from sqlalchemy.orm import Session

from ai_engine.embeddings.base_embedder import Embedder
from ai_engine.generation.base_llm_client import LlmClient, LlmMessage, LlmResult
from ai_engine.generation.cost_estimator import PriceTable
from ai_engine.generation.prompt_templates import (
    HARDENED_PROMPT_VERSION,
    INSUFFICIENT_CONTEXT_ANSWER,
    build_answer_messages,
)
from ai_engine.pipeline.context_builder import build_context_blocks, extract_citations, has_statement
from ai_engine.pipeline.prompt_guard import (
    inspect_user_question,
    leaks_system_prompt,
    sanitize_history,
    strip_external_images,
)
from ai_engine.pipeline.rag_config import HYBRID_RETRIEVAL, RAGConfig
from ai_engine.pipeline.rag_result import Citation, RagResult
from ai_engine.retrieval.hybrid_retriever import retrieve_hybrid
from ai_engine.retrieval.metadata_filters import RetrievalScope
from ai_engine.retrieval.vector_retriever import RetrievedChunk, retrieve

EXTRACTIVE_INTRO = "Hệ thống chưa cấu hình LLM nên chỉ hiển thị các đoạn tài liệu liên quan nhất:"
_SNIPPET_WORDS = 60
_ASK_FOR_STATEMENT = "Câu trả lời trên chỉ có số trích dẫn. Hãy trả lời câu hỏi bằng một câu đầy đủ, kèm số đoạn làm nguồn."


class RagPipeline:
    def __init__(
        self,
        *,
        embedder: Embedder,
        llm_for: Callable[[RAGConfig], LlmClient],
        price_table: PriceTable,
        clock: Callable[[], float] = time.perf_counter,
    ) -> None:
        self._embedder = embedder
        self._llm_for = llm_for
        self._price_table = price_table
        self._clock = clock

    def run(
        self,
        session: Session,
        *,
        question: str,
        user_id: uuid.UUID,
        config: RAGConfig,
        document_ids: Sequence[uuid.UUID] | None = None,
        history: Sequence[LlmMessage] | None = None,
    ) -> RagResult:
        started = self._clock()
        question = question.strip()
        if not question:
            raise ValueError("Câu hỏi rỗng")

        prior_messages = tuple(history or ())
        effective_question = question
        use_guard = config.prompt_version == HARDENED_PROMPT_VERSION and config.uses_llm
        if use_guard:
            decision = inspect_user_question(question)
            if decision.blocked:
                return self._result(INSUFFICIENT_CONTEXT_ANSWER, True, [], [], "llm", config, started, 0, 0)
            effective_question = decision.sanitized_question
            prior_messages = sanitize_history(prior_messages)

        retrieval_query = _contextualize_query(effective_question, prior_messages)
        query_vector = self._embedder.embed_query(retrieval_query)
        scope = RetrievalScope(user_id, document_ids)
        if config.retrieval_mode == HYBRID_RETRIEVAL:
            chunks = retrieve_hybrid(session, retrieval_query, query_vector, scope, top_k=config.top_k)
        else:
            chunks = retrieve(session, query_vector, scope, top_k=config.top_k)

        if not chunks:
            return self._result(INSUFFICIENT_CONTEXT_ANSWER, True, [], [], "none", config, started, None, None)

        if not config.uses_llm:
            return self._result(_extractive_answer(chunks), False, chunks, _cite_all(chunks), "extractive", config, started, None, None)

        messages = build_answer_messages(
            config.prompt_version, effective_question, build_context_blocks(chunks), history=prior_messages
        )
        llm = self._llm_for(config)
        generated = _generate_statement(llm, messages, config)
        answer = generated.text
        if use_guard:
            answer = strip_external_images(answer)
            if not answer or leaks_system_prompt(answer, messages[0].content, allowed=[INSUFFICIENT_CONTEXT_ANSWER]):
                answer = INSUFFICIENT_CONTEXT_ANSWER
        insufficient = _is_refusal(answer)
        citations = [] if insufficient else extract_citations(answer, chunks)
        return self._result(
            answer, insufficient, chunks, citations, "llm", config, started, generated.prompt_tokens, generated.completion_tokens
        )

    def _result(self, answer, insufficient, chunks, citations, mode, config, started, prompt_tokens, completion_tokens) -> RagResult:
        # Không gọi model thì chắc chắn không tốn phí API; có gọi thì ước tính theo bảng giá (không biết giá thì None).
        cost = (
            self._price_table.estimate(config.llm_provider, config.llm_model, prompt_tokens, completion_tokens)
            if mode == "llm"
            else Decimal(0)
        )
        return RagResult(
            answer=answer,
            insufficient_context=insufficient,
            contexts=list(chunks),
            citations=citations,
            mode=mode,
            llm_provider=config.llm_provider,
            llm_model=config.llm_model,
            prompt_version=config.prompt_version,
            latency_ms=int((self._clock() - started) * 1000),
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            estimated_cost=cost,
        )


def _generate_statement(llm: LlmClient, messages: list[LlmMessage], config: RAGConfig) -> LlmResult:
    """Gọi LLM; nếu câu trả lời chỉ có số trích dẫn thì hỏi lại đúng một lần. Token được cộng cả hai lần gọi."""
    first = llm.generate(messages, temperature=config.temperature, max_tokens=config.max_answer_tokens)
    if has_statement(first.text):
        return first
    follow_up = [*messages, LlmMessage("assistant", first.text), LlmMessage("user", _ASK_FOR_STATEMENT)]
    second = llm.generate(follow_up, temperature=config.temperature, max_tokens=config.max_answer_tokens)
    return LlmResult(
        text=second.text,
        prompt_tokens=_sum_tokens(first.prompt_tokens, second.prompt_tokens),
        completion_tokens=_sum_tokens(first.completion_tokens, second.completion_tokens),
    )


def _sum_tokens(first: int | None, second: int | None) -> int | None:
    # Provider không báo token ở một lần gọi thì tổng là không biết, không phải phần còn lại.
    return None if first is None or second is None else first + second


_REFUSAL = INSUFFICIENT_CONTEXT_ANSWER.rstrip(".").lower()
_CITATION_MARK = re.compile(r"\[\d+\]")
_MIN_STATEMENT_WORDS = 3


def _is_refusal(answer: str) -> bool:
    """Câu trả lời chỉ gồm câu từ chối (cho phép thêm lời dẫn ngắn hoặc trích dẫn thừa).

    Trả lời được một phần, có trích dẫn, rồi mới nói thiếu thông tin cho phần còn lại thì KHÔNG phải từ chối.
    """
    normalized = " ".join(answer.split()).lower()
    if _REFUSAL not in normalized or len(normalized) >= 2 * len(_REFUSAL):
        return False
    return not any(_is_cited_statement(part) for part in normalized.split(_REFUSAL))


def _is_cited_statement(text: str) -> bool:
    without_citations = _CITATION_MARK.sub(" ", text)
    return without_citations != text and len(re.findall(r"\w+", without_citations)) >= _MIN_STATEMENT_WORDS


def _snippet(text: str) -> str:
    words = text.split()
    return " ".join(words[:_SNIPPET_WORDS]) + (" ..." if len(words) > _SNIPPET_WORDS else "")


def _extractive_answer(chunks: Sequence[RetrievedChunk]) -> str:
    lines = [EXTRACTIVE_INTRO]
    for number, chunk in enumerate(chunks, start=1):
        lines.append(f"[{number}] {_snippet(chunk.content)}")
    return "\n".join(lines)


def _cite_all(chunks: Sequence[RetrievedChunk]) -> list[Citation]:
    return [Citation(number=number, chunk=chunk) for number, chunk in enumerate(chunks, start=1)]


def _contextualize_query(question: str, history: Sequence[LlmMessage]) -> str:
    """Bổ sung ngữ cảnh từ câu hỏi gần nhất khi người dùng hỏi nối tiếp trong cùng phiên chat."""
    if not history:
        return question
    recent_users = [m.content.strip() for m in history if m.role == "user" and m.content.strip()]
    if not recent_users:
        return question
    last_user = recent_users[-1][:240]
    return f"{last_user} — {question}"

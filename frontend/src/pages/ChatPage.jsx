import { useCallback, useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";

import AnswerSources from "../components/AnswerSources.jsx";
import FormattedMessage from "../components/FormattedMessage.jsx";
import {
  CheckIcon,
  CopyIcon,
  FilterIcon,
  PlusIcon,
  RotateCcwIcon,
  SendIcon,
  SparklesIcon,
} from "../components/Icons.jsx";
import ThinkingIndicator from "../components/ThinkingIndicator.jsx";
import { describeError } from "../formatting.js";
import { askQuestion, deleteSession, getSessionMessages, listSessions } from "../services/api/chatApi.js";
import { listDocuments } from "../services/api/documentApi.js";
import { getCapabilities, listConfigurations } from "../services/api/modelConfigApi.js";

const STARTER_PROMPTS = [
  "Khi phát hiện rò rỉ khóa API hoặc JWT, phải xoay vòng khóa trong bao lâu?",
  "Theo bảng phân cấp sự cố SRE, thời gian phản hồi và khắc phục SEV-1 là bao nhiêu?",
  "So sánh thời hạn lưu trữ trực tuyến nhật ký vận hành SRE và nhật ký tuân thủ.",
  "Số điện thoại đường dây nóng 24/7 của đội trực ca SRE là số nào?",
];

function fromHistory(message) {
  return {
    id: message.id,
    role: message.role,
    content: message.content,
    insufficient: message.insufficient_context,
    error: message.error_message,
    citations: message.citations,
    sources: message.sources,
    metrics: message.role === "assistant" && !message.error_message ? message.metrics : null,
  };
}

export default function ChatPage() {
  const [sessions, setSessions] = useState([]);
  const [activeSessionId, setActiveSessionId] = useState(null);
  const [messages, setMessages] = useState([]);
  const [question, setQuestion] = useState("");
  const [sending, setSending] = useState(false);
  const [error, setError] = useState(null);
  const [configs, setConfigs] = useState([]);
  const [configId, setConfigId] = useState("");
  const [capabilities, setCapabilities] = useState(null);
  const [readyDocs, setReadyDocs] = useState([]);
  const [docsLoaded, setDocsLoaded] = useState(false);
  const [selectedDocIds, setSelectedDocIds] = useState([]);
  const [scopeOpen, setScopeOpen] = useState(false);
  const [copiedId, setCopiedId] = useState(null);
  const endRef = useRef(null);

  const loadSessions = useCallback(async () => {
    try {
      setSessions((await listSessions()).items);
    } catch (caught) {
      setError(describeError(caught));
    }
  }, []);

  useEffect(() => {
    loadSessions();
    listConfigurations()
      .then((result) => setConfigs(result.items))
      .catch(() => setConfigs([]));
    getCapabilities()
      .then(setCapabilities)
      .catch(() => setCapabilities(null));
    listDocuments({ limit: 50 })
      .then((result) => {
        setReadyDocs((result?.items || []).filter((doc) => doc.status === "ready"));
        setDocsLoaded(true);
      })
      .catch(() => {
        setReadyDocs([]);
      });
  }, [loadSessions]);

  useEffect(() => {
    endRef.current?.scrollIntoView?.({ behavior: "smooth" });
  }, [messages, sending]);

  async function openSession(sessionId) {
    setError(null);
    setActiveSessionId(sessionId);
    try {
      setMessages((await getSessionMessages(sessionId)).items.map(fromHistory));
    } catch (caught) {
      setError(describeError(caught));
    }
  }

  function startNewConversation() {
    setActiveSessionId(null);
    setMessages([]);
    setError(null);
  }

  async function handleDeleteSession(session) {
    if (!window.confirm(`Xóa cuộc hội thoại "${session.title}"?`)) return;
    try {
      await deleteSession(session.id);
      if (session.id === activeSessionId) startNewConversation();
      await loadSessions();
    } catch (caught) {
      setError(describeError(caught));
    }
  }

  function toggleDocumentScope(docId) {
    setSelectedDocIds((current) =>
      current.includes(docId) ? current.filter((id) => id !== docId) : [...current, docId],
    );
  }

  async function handleCopyAnswer(message) {
    try {
      await navigator.clipboard?.writeText?.(message.content);
      setCopiedId(message.id);
      setTimeout(() => {
        setCopiedId((current) => (current === message.id ? null : current));
      }, 1800);
    } catch {
      // Bỏ qua nếu trình duyệt chặn clipboard.
    }
  }

  async function sendQuestionText(rawText) {
    const text = rawText.trim();
    if (!text || sending) return;
    setSending(true);
    setError(null);
    setQuestion("");
    setMessages((current) => [...current, { id: `local-${Date.now()}`, role: "user", content: text }]);
    try {
      const params = {
        question: text,
        sessionId: activeSessionId,
        modelConfigurationId: configId || undefined,
      };
      if (selectedDocIds.length > 0) {
        params.documentIds = selectedDocIds;
      }
      const answer = await askQuestion(params);
      setMessages((current) => [
        ...current,
        {
          id: answer.message_id,
          role: "assistant",
          content: answer.answer,
          insufficient: answer.insufficient_context,
          mode: answer.mode,
          citations: answer.citations,
          sources: answer.sources,
          metrics: answer.metrics,
        },
      ]);
      if (!activeSessionId) {
        setActiveSessionId(answer.session_id);
        loadSessions();
      }
    } catch (caught) {
      setMessages((current) => [
        ...current,
        {
          id: `error-${Date.now()}`,
          role: "assistant",
          content: "",
          error: describeError(caught),
          retryQuestion: text,
        },
      ]);
    } finally {
      setSending(false);
    }
  }

  async function handleSubmit(event) {
    event.preventDefault();
    await sendQuestionText(question);
  }

  return (
    <section className="chat-layout">
      <aside className="chat-sessions" aria-label="Các cuộc hội thoại">
        <button type="button" className="button button--primary" onClick={startNewConversation}>
          <PlusIcon size={15} />
          Cuộc hội thoại mới
        </button>
        {sessions.length === 0 ? (
          <p className="hint">Chưa có cuộc hội thoại nào.</p>
        ) : (
          <ul>
            {sessions.map((session) => (
              <li key={session.id} className={session.id === activeSessionId ? "active" : ""}>
                <button type="button" className="chat-sessions__open" onClick={() => openSession(session.id)}>
                  {session.title}
                </button>
                <button
                  type="button"
                  className="chat-sessions__delete"
                  aria-label={`Xóa cuộc hội thoại ${session.title}`}
                  onClick={() => handleDeleteSession(session)}
                >
                  ×
                </button>
              </li>
            ))}
          </ul>
        )}
      </aside>

      <div className="chat-main">
        <div className="chat-toolbar">
          <div>
            <h1>Hỏi đáp</h1>
            {docsLoaded && readyDocs.length > 0 && (
              <p className="hint">
                Hội thoại nhiều lượt có giữ ngữ cảnh · {readyDocs.length} tài liệu sẵn sàng
                {selectedDocIds.length > 0 ? ` (đang lọc ${selectedDocIds.length} tài liệu)` : ""}
              </p>
            )}
          </div>
          <div className="chat-toolbar__controls">
            {readyDocs.length > 0 && (
              <button
                type="button"
                className={`button button--ghost button--small${selectedDocIds.length > 0 ? " button--scope-active" : ""}`}
                aria-expanded={scopeOpen}
                onClick={() => setScopeOpen((open) => !open)}
              >
                <FilterIcon size={14} />
                {selectedDocIds.length > 0 ? `Phạm vi (${selectedDocIds.length})` : "Phạm vi tài liệu"}
              </button>
            )}
            <label className="chat-config">
              Cấu hình
              <select value={configId} onChange={(event) => setConfigId(event.target.value)}>
                <option value="">Mặc định của máy chủ</option>
                {configs.map((config) => (
                  <option key={config.id} value={config.id}>
                    {config.name}
                  </option>
                ))}
              </select>
            </label>
          </div>
        </div>

        {scopeOpen && readyDocs.length > 0 && (
          <div className="chat-scope" role="region" aria-label="Lọc phạm vi tài liệu">
            <div className="chat-scope__head">
              <span className="hint">Chọn tài liệu muốn giới hạn truy xuất (bỏ chọn hết để hỏi toàn bộ kho):</span>
              {selectedDocIds.length > 0 && (
                <button type="button" className="link-button" onClick={() => setSelectedDocIds([])}>
                  Chọn tất cả
                </button>
              )}
            </div>
            <div className="chat-scope__pills">
              {readyDocs.map((doc) => {
                const active = selectedDocIds.includes(doc.id);
                return (
                  <button
                    key={doc.id}
                    type="button"
                    className={`scope-pill${active ? " scope-pill--active" : ""}`}
                    aria-pressed={active}
                    onClick={() => toggleDocumentScope(doc.id)}
                  >
                    {doc.filename}
                  </button>
                );
              })}
            </div>
          </div>
        )}

        {docsLoaded && readyDocs.length === 0 && (
          <p className="notice">
            Bạn chưa có tài liệu nào ở trạng thái sẵn sàng. Hãy tải lên PDF, DOCX hoặc TXT tại trang{" "}
            <Link to="/documents">Tài liệu</Link> để bắt đầu hỏi đáp.
          </p>
        )}

        {capabilities && !capabilities.llm_configured && (
          <p className="notice" role="note">
            Máy chủ chưa cấu hình LLM: câu trả lời là các đoạn tài liệu liên quan nhất, chưa được viết lại bằng mô hình ngôn ngữ.
          </p>
        )}

        <div className="chat-messages" aria-live="polite">
          {messages.length === 0 && (
            <div className="empty-state chat-empty">
              <p>Đặt câu hỏi về các tài liệu bạn đã tải lên. Câu trả lời luôn kèm nguồn.</p>
              <div className="chat-starters" aria-label="Câu hỏi gợi ý">
                {STARTER_PROMPTS.map((prompt) => (
                  <button
                    key={prompt}
                    type="button"
                    className="starter-chip"
                    disabled={sending}
                    onClick={() => sendQuestionText(prompt)}
                  >
                    <SparklesIcon size={14} />
                    <span>{prompt}</span>
                  </button>
                ))}
              </div>
            </div>
          )}
          {messages.map((message) => (
            <article key={message.id} className={`message message--${message.role}`}>
              <div className="message__role">
                <span>{message.role === "user" ? "Bạn" : "Hệ thống"}</span>
                {!message.error && message.role === "assistant" && (
                  <div className="message__actions">
                    <div className="message__badges">
                      {message.mode === "extractive" && <span className="badge badge--uploaded">Không dùng LLM</span>}
                      {message.mode === "llm" && <span className="badge badge--ready">LLM</span>}
                      {message.insufficient && <span className="badge badge--processing">Không đủ thông tin</span>}
                    </div>
                    {message.content && (
                      <button
                        type="button"
                        className="icon-action"
                        aria-label="Sao chép câu trả lời"
                        onClick={() => handleCopyAnswer(message)}
                      >
                        {copiedId === message.id ? <CheckIcon size={13} /> : <CopyIcon size={13} />}
                        <span>{copiedId === message.id ? "Đã chép" : "Sao chép"}</span>
                      </button>
                    )}
                  </div>
                )}
              </div>
              {message.error ? (
                <div className="message__error-wrap">
                  <p className="alert alert--error" role="alert">
                    {message.error}
                  </p>
                  {message.retryQuestion && (
                    <button
                      type="button"
                      className="button button--ghost button--small"
                      disabled={sending}
                      onClick={() => sendQuestionText(message.retryQuestion)}
                    >
                      <RotateCcwIcon size={14} />
                      Thử lại
                    </button>
                  )}
                </div>
              ) : (
                <>
                  <FormattedMessage content={message.content} />
                  {message.role === "assistant" && (
                    <AnswerSources citations={message.citations} sources={message.sources} metrics={message.metrics} />
                  )}
                </>
              )}
            </article>
          ))}
          {sending && <ThinkingIndicator text="Đang tìm đoạn liên quan và tạo câu trả lời..." />}
          <div ref={endRef} />
        </div>

        {error && (
          <p className="alert alert--error" role="alert">
            {error}
          </p>
        )}

        <form className="chat-composer" onSubmit={handleSubmit}>
          <div className="chat-input">
            <label className="visually-hidden" htmlFor="chat-question">
              Câu hỏi
            </label>
            <textarea
              id="chat-question"
              rows={2}
              maxLength={2000}
              placeholder="Đặt câu hỏi về tài liệu (có thể hỏi nối tiếp trong cùng phiên)..."
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              onKeyDown={(event) => {
                if (event.key === "Enter" && !event.shiftKey) {
                  event.preventDefault();
                  handleSubmit(event);
                }
              }}
            />
            <button type="submit" className="button button--primary" disabled={sending || !question.trim()}>
              <SendIcon size={15} />
              Gửi
            </button>
          </div>
          <div className="chat-input-footer">
            <span className="hint">Enter để gửi · Shift+Enter để xuống dòng</span>
            <span className="hint mono">{question.length}/2000</span>
          </div>
        </form>
      </div>
    </section>
  );
}

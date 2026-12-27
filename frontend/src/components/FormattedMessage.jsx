// Bộ định dạng văn bản an toàn cho câu trả lời chatbot (không dùng dangerouslySetInnerHTML).
// Giữ nguyên văn bản thuần (kể cả ký hiệu [1]) khi không có cú pháp Markdown để tương thích tuyệt đối với DOM và test.

const INLINE_PATTERN = /(\*\*[^*]+\*\*|`[^`]+`)/g;

function renderInline(text) {
  if (!text.includes("**") && !text.includes("`")) {
    return text;
  }
  const parts = text.split(INLINE_PATTERN);
  return parts.map((part, index) => {
    if (part.startsWith("**") && part.endsWith("**") && part.length > 4) {
      return <strong key={index}>{part.slice(2, -2)}</strong>;
    }
    if (part.startsWith("`") && part.endsWith("`") && part.length > 2) {
      return (
        <code key={index} className="inline-code">
          {part.slice(1, -1)}
        </code>
      );
    }
    return part;
  });
}

export default function FormattedMessage({ content }) {
  if (!content) return null;

  const lines = content.split("\n");
  const hasList = lines.some((line) => /^\s*([-*]|\d+\.)\s+/.test(line));
  if (!hasList && !content.includes("**") && !content.includes("`")) {
    return <div className="message__content">{content}</div>;
  }

  const blocks = [];
  let listItems = [];
  let listType = null;

  function flushList() {
    if (listItems.length === 0) return;
    const ListTag = listType === "ol" ? "ol" : "ul";
    blocks.push(
      <ListTag key={`list-${blocks.length}`} className="chat-formatted__list">
        {listItems.map((item, idx) => (
          <li key={idx}>{renderInline(item)}</li>
        ))}
      </ListTag>,
    );
    listItems = [];
    listType = null;
  }

  lines.forEach((rawLine, index) => {
    const bulletMatch = rawLine.match(/^\s*[-*]\s+(.*)$/);
    const orderedMatch = rawLine.match(/^\s*\d+\.\s+(.*)$/);
    if (bulletMatch) {
      if (listType && listType !== "ul") flushList();
      listType = "ul";
      listItems.push(bulletMatch[1]);
    } else if (orderedMatch) {
      if (listType && listType !== "ol") flushList();
      listType = "ol";
      listItems.push(orderedMatch[1]);
    } else {
      flushList();
      if (rawLine.trim()) {
        blocks.push(
          <p key={`p-${index}`} className="chat-formatted__p">
            {renderInline(rawLine)}
          </p>,
        );
      }
    }
  });
  flushList();

  return <div className="message__content chat-formatted">{blocks}</div>;
}

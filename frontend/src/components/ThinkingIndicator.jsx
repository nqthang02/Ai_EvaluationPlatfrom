// Lucian UX/UI Prompt #453 · MIT License (c) 2026 Seokwoooo · https://lucianlabs.dev/uxui-prompt/#453
export default function ThinkingIndicator({ text = "Đang truy xuất tài liệu và tạo câu trả lời..." }) {
  return (
    <div className="ux u453-inline page-message" role="status" aria-live="polite">
      <span className="u453-ic" aria-hidden="true">
        <svg viewBox="0 0 24 24">
          <path d="M12 1.6c.8 5.3 5.1 9.6 10.4 10.4-5.3.8-9.6 5.1-10.4 10.4C11.2 17.1 6.9 12.8 1.6 12 6.9 11.2 11.2 6.9 12 1.6Z" />
        </svg>
      </span>
      <span className="u453-a">{text}</span>
    </div>
  );
}

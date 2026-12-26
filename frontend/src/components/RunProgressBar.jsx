// Lucian UX/UI Prompt #083 · MIT License (c) 2026 Seokwoooo · https://lucianlabs.dev/uxui-prompt/#083
export default function RunProgressBar({
  completed = 0,
  total = 0,
  status = "running",
  label,
}) {
  const isDeterminate = total > 0 && (completed > 0 || status === "completed");
  const ratio = total > 0 ? Math.min(1, Math.max(0, completed / total)) : 0;
  const percent = Math.round(ratio * 100);
  const isDone = status === "completed";

  return (
    <div
      className={`ux u083-bar progress${isDeterminate ? " is-det" : ""}${isDone ? " is-done" : ""}`}
      role="progressbar"
      aria-valuenow={completed}
      aria-valuemax={total}
      aria-label={label || `Tiến độ ${completed} / ${total}`}
    >
      <div className="u083-meta">
        <span className="u083-status-label">
          <span className="u083-dot" aria-hidden="true" />
          {label || (status === "pending" ? "Đang chờ hàng đợi..." : "Đang thực thi...")}
        </span>
        <span className="progress__label">
          {completed} / {total} ({percent}%)
        </span>
      </div>
      <div className="u083-trk">
        <span className="u083-seg a" aria-hidden="true" />
        <span className="u083-seg b" aria-hidden="true" />
        <span
          className="u083-fill progress__fill"
          style={{ "--p": ratio.toFixed(4) }}
        />
      </div>
    </div>
  );
}

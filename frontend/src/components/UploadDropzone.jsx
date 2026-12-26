// Lucian UX/UI Prompt #032 · MIT License (c) 2026 Seokwoooo · https://lucianlabs.dev/uxui-prompt/#032
export default function UploadDropzone({
  fileInputRef,
  dragActive,
  uploading,
  onDragOver,
  onDragLeave,
  onDrop,
  onFileChange,
}) {
  return (
    <div
      className={`ux u032-wrap dropzone${dragActive ? " is-over dropzone--active" : ""}`}
      onDragOver={onDragOver}
      onDragLeave={onDragLeave}
      onDrop={onDrop}
    >
      <svg className="u032-dash" aria-hidden="true">
        <rect x="1" y="1" width="calc(100% - 2px)" height="calc(100% - 2px)" rx="13" />
      </svg>
      <div className="u032-content">
        <span className="u032-orb" aria-hidden="true">
          <svg viewBox="0 0 28 28">
            <path d="M8.5 20.5H7a5 5 0 0 1-.6-10 7 7 0 0 1 13.4-1.6A5.5 5.5 0 0 1 21 20.5h-1.5M14 13v10M10.5 16.5L14 13l3.5 3.5" />
          </svg>
        </span>
        <div className="u032-copy">
          <p className="u032-title">Kéo thả tài liệu vào đây để nạp vào kho RAG</p>
          <p className="hint">Hỗ trợ PDF, DOCX, TXT · Tối đa 20 MB mỗi file · Có thể chọn nhiều file</p>
        </div>
        <button
          type="button"
          className="button button--primary"
          disabled={uploading}
          onClick={() => fileInputRef.current?.click()}
        >
          {uploading ? "Đang tải lên..." : "Chọn file"}
        </button>
      </div>
      <input
        ref={fileInputRef}
        type="file"
        multiple
        accept=".pdf,.docx,.txt"
        onChange={onFileChange}
        className="visually-hidden"
        aria-label="Chọn file tài liệu"
      />
    </div>
  );
}

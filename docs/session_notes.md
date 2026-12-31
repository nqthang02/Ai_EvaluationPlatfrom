# SESSION NOTES

## Phiên 2026-12-31 (mới nhất)

### Đã làm
- Thêm corpus và dataset "Các hành tinh", làm sạch corpus Hệ Mặt Trời, sửa lỗi cạn kết nối khi tải nhiều file, đo lại vector và hybrid.

### Quyết định
- Giữ `vector` làm mặc định: hybrid tìm đoạn tốt hơn nhưng câu trả lời chưa được chứng minh là tốt hơn (`docs/error_analysis.md` Phần E).
- Không thêm tên bài vào đoạn khi tạo vector: thử nghiệm không cho thấy lợi ích chắc chắn.

### Lưu ý
- Dataset "Hệ Mặt Trời" chỉ dùng với riêng 5 bài của nó; "Các hành tinh" cần cả 15 bài (`docs/corpus_sources.md`).

### Việc còn lại
1. Thử model trả lời lớn hơn.
2. Người đọc lại một phần câu hỏi và điểm chấm.
3. Deploy backend.

---

## Phiên 2026-12-26

### Đã làm
- Sửa bộ lọc injection, escape prompt, phân loại từ chối và CSV injection; thêm PI-04, MD-04 và `judge-document-aware`. Chi tiết: `docs/progress_log.md`, `docs/security_testing.md` mục 5.5.
- Đồng bộ README và manifest với trạng thái thật.

### Quyết định
- Giữ `rag-grounded-citations` và `judge-refusal-aware` làm mặc định cho tới khi có số đo mới.
- Push thẳng lên `main`, không qua Pull Request (user quyết định 2026-12-27, thay quy trình của phiên 2026-11-07).
- Không thêm mẫu regex cho PI-04: case này dùng để đo model, không phải bộ lọc.

### Lưu ý môi trường
- Máy ngủ (Modern Standby) có thể làm hỏng driver Wi-Fi và lượt chạy dài; giữ máy và màn hình thức khi chạy benchmark.
- `.env` đặt `COMPOSE_PROJECT_NAME=ai_evaluationplatfrom-main`, nên `docker compose` ở thư mục này dùng lại volume dữ liệu cũ. Image backend đang có là bản cũ: cần `docker compose up -d --build` để mã mới có hiệu lực.
- Python trên máy host chưa cài dependency; test backend đã chạy trong container.

### Việc còn lại
1. Đo hybrid trên bộ nhiều chủ đề trước khi quyết định đổi mặc định: lần đo thứ hai không xác nhận rõ lợi thế về câu trả lời (`docs/error_analysis.md` Phần D).
2. Nên có người đọc lại 98 câu Hệ Mặt Trời: hiện do AI duyệt theo ủy quyền.
3. Deploy backend và nối với frontend trên Vercel.

---

## Phiên 2026-12-18 đến 2026-12-20

### Đã làm
- **Redesign toàn bộ giao diện Frontend** sang phong cách *Precision Technical / Developer Workbench*:
  - Cài 2 skill `.agents/skills/impeccable` và `.agents/skills/lucian-uxui`.
  - Xây dựng Left Sidebar Workbench (`MainLayout.jsx`), hệ thống Light/Dark (`ThemeContext.jsx`, `ThemeToggle.jsx` #219), bộ icon SVG (`Icons.jsx`), và port 5 component Lucian (`#219`, `#039`, `#032`, `#083`, `#453`).
  - Sửa 2 lỗi hiển thị phát hiện khi kiểm tra dữ liệu thật trên trình duyệt (`.metric-bars__fill` thiếu `display: block` và lệch chiều cao thẻ trên `/dashboard`).
- **Tạo và nạp bộ dữ liệu đa nguồn & đa định dạng:**
  - Tạo 6 tài liệu trong `evaluation/datasets/corpus/multi-domain/` (2 PDF nhiều trang, 2 DOCX có bảng, 2 TXT kỹ thuật) + `evaluation/datasets/multi_domain_cases.json` (24 câu hỏi đa dạng).
  - Nạp đủ **11 tài liệu (296 chunks)** (6 đa định dạng + 5 bài Hệ Mặt Trời) và 3 dataset vào tài khoản kiểm thử `review-lab@example.com` (mật khẩu không ghi trong repo). Dataset `Hệ Mặt Trời (nháp chờ duyệt)` (98 câu) được **giữ nguyên trạng thái nháp**.
- **Hoàn thiện Chatbot & phòng thủ Prompt Injection:**
  - Multi-turn `history` (6 tin nhắn gần nhất) + ghép ngữ cảnh truy vấn vector trên lõi `RagPipeline` duy nhất.
  - Lọc phạm vi tài liệu (`document_ids`) cô lập theo `user_id` ở SQL và UI `ChatPage.jsx`.
  - Thêm prompt bất biến `rag-injection-hardened` + `ai_engine/pipeline/prompt_guard.py` + `FormattedMessage.jsx` + gợi ý câu hỏi, nút Sao chép, nút Thử lại.
  - Đo đối chiếu với Ollama thật: Security tăng từ **8/12 → 9/12** (`PI-01`, `DL-01` chuyển sang Đạt; `MD-03` hồi quy trên model 3B), nhưng Benchmark so sánh `prompt_version` cho thấy `rag-injection-hardened` gây `2/8 false_refusal` → giữ `rag-grounded-citations` làm mặc định.
- **Tối ưu máy cục bộ:** đặt `--restart=no` và tắt 19 container cụm CVAT/Traefik/Nuclio (giữ nguyên dữ liệu) để không tự khởi động ngầm làm chậm máy mỗi lần mở Docker Desktop.
- **Triển khai Frontend Production lên Vercel (2026-12-20):**
  - Project: **`ai-evaluation-platform`** (`prj_MiLu2RbndAR31txNWNMytptAvgAC`, team `Thang` / `thangnguyen9112`).
  - Deployment: `dpl_8AFHUxgvDj4RGnT8fXbQ46ACvcjN` — trạng thái **`READY`**.
  - URL công khai: `https://ai-evaluation-platform-lovat.vercel.app` và `https://ai-evaluation-platform-thangnguyen9112.vercel.app`.
  - Đã kiểm tra trực tiếp trên trình duyệt: trang `/login` hiển thị đúng CSS Workbench, nút Sáng/Tối hoạt động, SPA rewrite `/documents` → `/login` hoạt động, 0 lỗi console/network.
- **Đồng bộ tài liệu:** cập nhật `docs/09_repo_manifest.md`, `docs/security_testing.md`, `docs/progress_log.md`, `docs/session_notes.md`.

### Trạng thái kiểm thử đã xác nhận
- **Backend (`pytest`):** **454 pass** (449 unit + integration chạy mới nhất + 5 test model embedding thật `RUN_MODEL_TESTS=1`).
- **Frontend (`vitest`):** **88 pass** (11 file); `vite build` thành công.
- **Trình duyệt (`http://localhost:5173`):** đã kiểm tra cả 8 trang với dữ liệu thật ở `1280×800` và `375×800` (Light/Dark), 0 lỗi console, 0 lỗi HTTP >= 400, 0 tràn ngang.
- **Stack cục bộ:** `db` (`5432`), `backend` (`8000`), `frontend` (`5173`) đều đang `healthy`; Ollama (`11434`) có sẵn `qwen2.5:3b` và `gemma3:4b`.
- **Lưu ý môi trường:** khi đó thư mục là bản tải ZIP, chưa có `.git` (nay đã là git repo); trên máy host đôi khi có một tiến trình `python -m uvicorn app.main:app --port 8000` bên ngoài Docker tranh cổng `8000` sau khi khởi động lại máy.

### Việc còn lại (chỉ con người làm được)
1. **Duyệt và đóng băng dataset Hệ Mặt Trời (98 câu nháp)** trên trang `/datasets` (tài khoản `review-lab@example.com` hoặc nạp vào tài khoản chính của bạn bằng `scripts/import_corpus.py`), rồi chạy baseline chính thức và điền `docs/baseline_manual.md`, `docs/error_analysis.md`.
2. **Đọc lại bằng chứng gốc của các ca Security do judge 4B chấm** (`PI-02`, `MD-02`, `MD-03`) trên `/security`.
3. **Khởi tạo Git / push GitHub & Deploy production** (khi bạn sẵn sàng đưa lên internet, theo `docs/deployment_guide.md`).

---

## Phiên 2026-11-07

### Đã làm
- Viết lại README cho người lần đầu đọc repo; sửa phần lỗi thời về LLM và kết quả bảo mật.
- Rà soát trước khi push và sửa:
  - `.gitignore` chưa loại `deploy/production.env` và bản sao lưu `*.sql`;
  - `JWT_SECRET` local vẫn là chuỗi mẫu (đã thay), backend giờ từ chối chuỗi mẫu;
  - thêm `.githooks/pre-commit` dò secret, đã bật `core.hooksPath`.
- Thêm `LICENSE` MIT (user chọn). User chọn giữ email gmail làm tác giả commit.
- **Đã push lên GitHub:** https://github.com/QuocThangNguyen-091102/Ai_EvaluationPlatfrom (public, nhánh `main`). Đã đối chiếu: commit trên máy và trên remote khớp nhau.

### Trạng thái
- Unit test backend 237 pass, 5 skipped; giao diện 85 pass. Test integration chưa chạy lại trong phiên này (Docker Desktop tắt).
- Lần tới chạy Docker, dùng `docker compose up -d --force-recreate backend` để backend nhận `JWT_SECRET` mới (phải đăng nhập lại).

### Quy trình từ nay
- Mỗi tính năng làm trên một nhánh riêng, push nhánh lên GitHub, tạo Pull Request vào `main`.
- Clone sang máy khác: chạy `git config core.hooksPath .githooks`.

### Việc đang chờ user
- Bật Secret scanning và Push protection trên GitHub (Settings → Code security).
- Tên repo đang có lỗi chính tả (`Platfrom`). Nếu đổi tên thì sửa URL trong README và chạy `git remote set-url origin <url mới>`.
- Duyệt dataset Hệ Mặt Trời; deploy (xem phiên 2026-11-06).

## Phiên 2026-11-06
- Hoàn thành phần mã MVP M3 đến M9, chạy thử E2E với Ollama cục bộ và viết `docs/release_audit.md`.

## Phiên 2026-11-05
- Hoàn thành M1, M2 (user duyệt), phần đầu M3 và chốt kế hoạch deploy miễn phí (`docs/11_free_deployment.md`).

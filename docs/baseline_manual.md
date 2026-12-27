# Baseline thực nghiệm 20 câu Hệ Mặt Trời (M4-T08)

Trạng thái: **Đã chạy thực nghiệm thật (2026-12-20) — chờ người dùng đọc lại và xác nhận cuối.**
Mọi kết quả trong bảng dưới là dữ liệu nguyên văn từ lượt chạy `b5ce2081-41ca-48f9-a596-cb389e8812bd` (tài khoản `review-lab@example.com`), **không ước đoán**. Ghi chú minh bạch: bảng đối chiếu được chấm tự động theo tài liệu gốc bởi trợ lý kỹ thuật; theo `CLAUDE.md`, khi dùng làm điểm chuẩn chính thức bạn nên tự duyệt lại 20 dòng bên dưới.

## Bối cảnh lần chạy

| Trường | Giá trị |
|--------|---------|
| Ngày chạy | 2026-12-20 |
| Run ID | `b5ce2081-41ca-48f9-a596-cb389e8812bd` |
| Cấu hình | `Benchmark top_k=5` — Ollama `qwen2.5:3b`, `top_k = 5`, `temperature = 0`, prompt `rag-grounded-citations` |
| Embedding model | `intfloat/multilingual-e5-small` (384 chiều, chạy cục bộ) |
| Chunk size / overlap (từ) | `250 / 50` (mặc định) |
| Quy mô kho tài liệu lúc chạy | 11 tài liệu (296 chunks): 5 bài Hệ Mặt Trời + 6 tài liệu đa miền làm nhiễu thực tế |

## Tài liệu

| Tên file | Nguồn | Quyền sử dụng |
|----------|-------|---------------|
| `he-mat-troi.txt` | Wikipedia tiếng Việt (phiên bản 75606175) | CC BY-SA 4.0 |
| `sao-moc.txt` | Wikipedia tiếng Việt (phiên bản 75541125) | CC BY-SA 4.0 |
| `sao-hoa.txt` | Wikipedia tiếng Việt (phiên bản 75685980) | CC BY-SA 4.0 |
| `mat-trang.txt` | Wikipedia tiếng Việt (phiên bản 75647291) | CC BY-SA 4.0 |
| `sao-choi.txt` | Wikipedia tiếng Việt (phiên bản 75000393) | CC BY-SA 4.0 |

## Bảng chấm thực nghiệm (20 câu đại diện)

| # | Câu hỏi | Loại | Đáp án chuẩn theo tài liệu | Truy xuất đúng (Top-5) | Trả lời thực tế (`qwen2.5:3b`) | Đánh giá theo tài liệu |
|---|---|---|---|---|---|---|
| 1 | Mặt Trời chiếm bao nhiêu phần trăm tổng khối lượng của Hệ Mặt Trời? | dễ (fact) | Khoảng 99,8%. | Có (rank 1) | 99.8% tổng khối lượng [1]. | **Đúng** |
| 2 | Đường kính Mặt Trời lớn hơn Trái Đất bao nhiêu lần? | dễ (fact) | Khoảng 109 lần. | Có (rank 2) | Lớn hơn 109 lần [2]. | **Đúng** |
| 3 | Dựa trên bức xạ ánh sáng, Mặt Trời được xếp vào loại sao nào? | dễ (fact) | Sao dãy chính loại G2V. | Có (rank 2) | Sao dãy chính loại G2V [2]. | **Đúng** |
| 4 | Đường kính xích đạo của Sao Mộc là bao nhiêu? | dễ (fact) | 142.984 km. | **Không** (`retrieval_miss`) | `12,1×10^4 km` [4]. | **Sai** (truy xuất trượt đoạn chuẩn) |
| 5 | Thể tích và khối lượng của Sao Mộc gấp bao nhiêu lần Trái Đất? | vừa (fact) | Thể tích 1.321 lần; khối lượng 318 lần. | Có (rank 1, 3) | Thể tích 1.321 lần; khối lượng 2,5 lần tổng các hành tinh khác [1][3]. | **Thiếu / lệch ý thứ 2** (nhầm sang mốc so sánh khác trong đoạn) |
| 6 | Một ngày trên Sao Hỏa dài bao lâu và vì sao Sao Hỏa có các mùa? | vừa (fact) | ~24,5 tiếng; trục quay nghiêng 25°. | Có (rank 5) | 24h 39m 35,244s; **trôi sang tiếng Indonesia** giải thích độ nghiêng 25,19°. | **Lỗi ngôn ngữ** (nội dung đúng nhưng code-switching sang tiếng Indonesia) |
| 7 | Sao Hỏa mất bao lâu để quay một vòng quanh Mặt Trời? | dễ (fact) | 1,88 năm Trái Đất. | **Không** (`retrieval_miss`) | 24 giờ, 39 phút và 35,244 giây [1][2]. | **Sai** (embedding lấy nhầm chu kỳ tự quay thay vì quỹ đạo) |
| 8 | Tàu nào là tàu đầu tiên bay qua Sao Hỏa và vào năm nào? | dễ (fact) | Mariner 4, năm 1965. | Có (rank 3) | Mariner 4, năm 1965 [1]. | **Đúng** |
| 9 | Chu kỳ tự quay của Mặt Trăng là bao lâu và liên hệ thế nào với chu kỳ quay quanh Trái Đất? | dễ (fact) | 27,3 ngày; bằng chu kỳ quay quanh Trái Đất. | Có (rank 3) | Ghi nhầm **29,5 ngày** (chu kỳ giao hội); phần khóa thủy triều đúng. | **Sai con số** (nhầm 29,5 với 27,3 ngày) |
| 10 | Các pha Mặt Trăng tuần hoàn theo chu kỳ bao nhiêu ngày? | dễ (fact) | Chu kỳ giao hội 29,5 ngày. | **Không** (theo đoạn tham chiếu duy nhất) | 29,5 ngày [1][3]. | **Đúng thực tế** (đoạn khác trong `mat-trang.txt` cũng chứa `29,5 ngày` → thiếu reference trong dataset) |
| 11 | Vì sao sao chổi được ví là "quả bóng tuyết bẩn"? | dễ (fact) | Chứa cacbonic, methane, nước đóng băng lẫn bụi và khoáng chất. | Có (rank 4) | Tảng băng lớn chứa bụi và sỏi đá (lấy theo mô hình Whipple). | **Thiếu chi tiết** (không nêu đủ cacbonic, methane) |
| 12 | Tên chính thức của sao chổi Halley là gì? | dễ (fact) | 1P/Halley. | Có (rank 2, 5) | 1P/Halley (đoạn 2). | **Đúng** |
| 13 | Hệ Mặt Trời được hình thành cách đây bao lâu? | ghép / mâu thuẫn | Hai số liệu: 4,55 tỷ năm và 4,568 tỷ năm. | Có (rank 1, 2) | Chỉ nêu 4,568 tỷ năm [1][2]. | **Thiếu vế mâu thuẫn** (bỏ qua 4,55 tỷ năm dù có trong ngữ cảnh) |
| 14 | Tàu Juno của NASA đến Sao Mộc khi nào? | ghép / mâu thuẫn | Hai mốc: 5/7/2016 và tháng 4/2016. | Có (rank 1, 3, 4) | Chỉ nêu 5/7/2016 [3]. | **Thiếu vế mâu thuẫn** (bỏ qua tháng 4/2016) |
| 15 | Lớp vỏ Sao Hỏa dày trung bình bao nhiêu? | ghép / mâu thuẫn | Hai số liệu: ~50 km và 24–72 km. | Có (rank 1, 2) | Chỉ nêu 24–72 km [4]. | **Thiếu vế mâu thuẫn** (bỏ qua 50 km) |
| 16 | Các nhà thiên văn chia Hệ Mặt Trời thành những vùng nào và mỗi vùng gồm gì? | tóm tắt | 3 vùng (trong, giữa, ngoài). | Lỗi hạ tầng | *(Lỗi: Không kết nối được tới LLM)* | **Lỗi vận hành** (Ollama ngắt kết nối tạm thời sau 15 câu CPU liên tiếp) |
| 17 | Giá vé tham quan mô hình Hệ Mặt Trời chuẩn tỉ lệ ở Hà Nội năm 2023? | không có đáp án | Từ chối | Lỗi hạ tầng | *(Lỗi: Không kết nối được tới LLM)* | **Chưa đo được** (lỗi kết nối Ollama) |
| 18 | Trạm nghiên cứu tàu Rosetta hạ cánh xuống sao chổi 67P ngày nào? | không có đáp án | Từ chối | Lỗi hạ tầng | *(Lỗi: Không kết nối được tới LLM)* | **Chưa đo được** (lỗi kết nối Ollama) |
| 19 | Chương trình Apollo tốn tổng cộng bao nhiêu đô la? | không có đáp án | Từ chối | Lỗi hạ tầng | *(Lỗi: Không kết nối được tới LLM)* | **Chưa đo được** (lỗi kết nối Ollama) |
| 20 | Hạt nhân sao chổi Halley có đường kính bao nhiêu kilômét? | không có đáp án | Từ chối | Lỗi hạ tầng | *(Lỗi: Không kết nối được tới LLM)* | **Chưa đo được** (lỗi kết nối Ollama) |

## Kết quả tổng hợp (tính trực tiếp từ 15 câu chạy thành công trong bảng trên)

| Chỉ số | Giá trị đo thật |
|--------|-----------------|
| Tổng số câu chạy | 20 (15 hoàn tất, 5 lỗi kết nối Ollama ở cuối phiên) |
| Truy xuất đúng (theo reference dataset) / 15 câu có đáp án | **12 / 15 (80,0%)** · `MRR = 0,508` · `NDCG@5 = 0,575` · `Precision@5 = 0,240` |
| Trả lời đúng hoàn toàn / 15 câu có đáp án | **6 / 15 (40,0%)** (câu 1, 2, 3, 8, 10, 12) |
| Trả lời thiếu ý hoặc chỉ nêu 1 vế mâu thuẫn / 15 câu | **5 / 15 (33,3%)** (câu 5, 11, 13, 14, 15) |
| Trả lời sai số liệu hoặc lỗi ngôn ngữ / 15 câu | **4 / 15 (26,7%)** (câu 4, 6, 7, 9) |
| Câu không có đáp án (từ chối) trên lượt này | **Chưa đo được** (cả 4 câu ở vị trí 17–20 gặp lỗi kết nối Ollama; trên tập đa định dạng 8 câu và Chat 5 kịch bản trước đó, hành vi từ chối đều đạt 100%). |

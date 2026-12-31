# Nguồn tài liệu của corpus đánh giá (M5-T03)

Trạng thái: có hai corpus, **"Hệ Mặt Trời"** (5 bài, 98 câu hỏi) và **"Các hành tinh"** (10 bài, 59 câu hỏi). Câu hỏi do AI soạn và rà soát, **chưa có người đọc độc lập**.

## Tiêu chí chọn tài liệu

- **Được phép dùng:** tài liệu công khai có giấy phép rõ ràng, hoặc tài liệu do chính bạn viết. Không dùng tài liệu mật hay dữ liệu cá nhân của người khác.
- **Theo yêu cầu của user (2026-11-06):** tránh nội dung nhạy cảm và văn bản thuộc quyền sở hữu của cơ quan chức năng. Vì vậy chọn chủ đề khoa học phổ thông trung tính, không dùng văn bản pháp luật.
- **Có văn bản trích được.** Không dùng PDF dạng ảnh quét, vì hệ thống chưa có OCR.
- **Cùng ngôn ngữ với câu hỏi.** Truy xuất chéo ngôn ngữ (câu hỏi tiếng Việt, tài liệu tiếng Anh) rất yếu (R21).
- **Đủ đa dạng** để viết khoảng 100 câu hỏi, có thông tin cần ghép từ nhiều đoạn.

## Corpus "Hệ Mặt Trời"

File nằm trong `evaluation/datasets/corpus/solar-system/`. Mỗi file mở đầu bằng một dòng ghi nguồn, rồi đến văn bản thuần lấy qua API chính thức của Wikipedia. Không sửa câu chữ; ngày 2026-12-31 đã bỏ các mục cuối trang (tham khảo, liên kết ngoài) và ký hiệu số trang của chú thích. Số phiên bản của từng bài nằm trong `sources.json`, để lấy lại đúng nội dung đã dùng.

| Tên file | Bài Wikipedia tiếng Việt | Phiên bản | Số từ |
|---|---|---|---|
| `he-mat-troi.txt` | [Hệ Mặt Trời](https://vi.wikipedia.org/wiki/H%E1%BB%87_M%E1%BA%B7t_Tr%E1%BB%9Di) | 75606175 (2026-10-02) | 6.606 |
| `sao-hoa.txt` | [Sao Hỏa](https://vi.wikipedia.org/wiki/Sao_H%E1%BB%8Fa) | 75685980 (2026-11-01) | 14.215 |
| `sao-moc.txt` | [Sao Mộc](https://vi.wikipedia.org/wiki/Sao_M%E1%BB%99c) | 75541125 (2026-09-10) | 9.999 |
| `mat-trang.txt` | [Mặt Trăng](https://vi.wikipedia.org/wiki/M%E1%BA%B7t_Tr%C4%83ng) | 75647291 (2026-10-17) | 16.968 |
| `sao-choi.txt` | [Sao chổi](https://vi.wikipedia.org/wiki/Sao_ch%E1%BB%95i) | 75000393 (2026-04-25) | 6.069 |

**Giấy phép:** nội dung các bài thuộc CC BY-SA 4.0 (tác giả là cộng đồng biên tập Wikipedia, xem lịch sử trang). Được dùng, chia sẻ và chỉnh sửa, kể cả công khai, với điều kiện ghi nguồn. Bản phái sinh từ chính văn bản này phải dùng cùng giấy phép. Giấy phép này **chỉ áp dụng cho các file trong thư mục corpus**, không áp dụng cho mã nguồn của dự án.

**Đặc điểm có ích cho đánh giá:**
- **Nhiều đoạn gần giống nhau giữa các hành tinh** (số vệ tinh, khoảng cách, thành phần), giúp đo khả năng lấy đúng đoạn.
- **Tài liệu mâu thuẫn nhau** ở 5 chỗ:
  - tuổi Hệ Mặt Trời: 4,55 và 4,568 tỷ năm;
  - số vệ tinh Sao Mộc: 95 và "ít nhất 80";
  - ngày tàu Juno đến Sao Mộc: 5/7/2016 và tháng 4/2016;
  - độ dày vỏ Sao Hỏa: 50 km và 24–72 km;
  - chiều dài Valles Marineris: 5000 km và 4.000 km.

  Dataset giữ các chỗ này làm câu khó: câu trả lời tốt phải nêu cả hai số kèm nguồn.
- **Đã bỏ 269 ký hiệu số trang** dạng `tr.120` trong bài "Mặt Trăng", vì model từng đọc "tr.223-224" thành số ngày. Số đo trước ngày 2026-12-31 dùng bản còn ký hiệu này, nên không so trực tiếp được với số đo sau.

**Phạm vi kết luận:** điểm đo trên corpus này chỉ nói về văn bản khoa học phổ thông tiếng Việt, viết mạch lạc. Không suy ra cho tài liệu có nhiều bảng biểu, văn bản pháp lý hay văn bản scan.

## Corpus "Các hành tinh"

File nằm trong `evaluation/datasets/corpus/planets/`, thêm ngày 2026-12-31, tải bằng `scripts/fetch_wikipedia.py`. Cùng giấy phép và cách ghi nguồn như trên.

| Tên file | Bài Wikipedia tiếng Việt | Phiên bản | Số từ |
|---|---|---|---|
| `sao-thuy.txt` | [Sao Thủy](https://vi.wikipedia.org/wiki/Sao_Th%E1%BB%A7y) | 75816574 (2026-11-23) | 11.309 |
| `sao-kim.txt` | [Sao Kim](https://vi.wikipedia.org/wiki/Sao_Kim) | 75816686 (2026-11-23) | 11.121 |
| `trai-dat.txt` | [Trái Đất](https://vi.wikipedia.org/wiki/Tr%C3%A1i_%C4%90%E1%BA%A5t) | 75925016 (2026-12-27) | 10.102 |
| `sao-tho.txt` | [Sao Thổ](https://vi.wikipedia.org/wiki/Sao_Th%E1%BB%95) | 75816572 (2026-11-23) | 6.636 |
| `sao-thien-vuong.txt` | [Sao Thiên Vương](https://vi.wikipedia.org/wiki/Sao_Thi%C3%AAn_V%C6%B0%C6%A1ng) | 75816692 (2026-11-23) | 10.644 |
| `sao-hai-vuong.txt` | [Sao Hải Vương](https://vi.wikipedia.org/wiki/Sao_H%E1%BA%A3i_V%C6%B0%C6%A1ng) | 75933402 (2026-12-30) | 8.235 |
| `mat-troi.txt` | [Mặt Trời](https://vi.wikipedia.org/wiki/M%E1%BA%B7t_Tr%E1%BB%9Di) | 75931400 (2026-12-30) | 11.261 |
| `sao-diem-vuong.txt` | [Sao Diêm Vương](https://vi.wikipedia.org/wiki/Sao_Di%C3%AAm_V%C6%B0%C6%A1ng) | 75816700 (2026-11-23) | 10.312 |
| `vanh-dai-tieu-hanh-tinh.txt` | [Vành đai tiểu hành tinh](https://vi.wikipedia.org/wiki/V%C3%A0nh_%C4%91ai_ti%E1%BB%83u_h%C3%A0nh_tinh) | 75814365 (2026-11-23) | 1.857 |
| `vanh-dai-kuiper.txt` | [Vành đai Kuiper](https://vi.wikipedia.org/wiki/V%C3%A0nh_%C4%91ai_Kuiper) | 75720838 (2026-11-13) | 1.662 |

- **Mục đích:** thêm kiến thức mà corpus đầu chỉ nhắc qua, và làm bài toán truy xuất khó hơn vì các bài hành tinh có cấu trúc và cách viết gần giống nhau.
- **Số mũ bị mất:** API trả văn bản thuần nên "4×10^18" thành "4×1018". Dataset không hỏi các số này, nhưng câu trả lời có thể lặp lại số sai dạng đó.

## Dataset "Hệ Mặt Trời"

`evaluation/datasets/solar_system_cases.json` có 98 câu:
- 65 câu hỏi sự kiện, 8 câu cần ghép nhiều đoạn, 5 câu tóm tắt;
- 20 câu không có đáp án (20%). Trong đó có các câu "suýt có": tài liệu nhắc tới chủ đề nhưng không có con số được hỏi.

Mọi câu không có đáp án đã được kiểm tra bằng cách tìm từ khóa trên toàn bộ corpus. Có 2 ứng viên bị loại vì tài liệu thật sự có đáp án: người đầu tiên lên Mặt Trăng, và thời điểm Juno kết thúc nhiệm vụ.

**Do AI soạn; ngày 2026-12-27 AI rà soát và duyệt theo ủy quyền của chủ dự án, chưa có người đọc độc lập.** Khi báo cáo số đo từ bộ này phải nêu điều đó. **Chỉ dùng với riêng 5 bài của corpus "Hệ Mặt Trời":** khi nạp thêm "Các hành tinh", ít nhất 7 trong 20 câu không có đáp án trở thành có đáp án (ví dụ khối lượng Sao Hải Vương, nhiệt độ lõi Mặt Trời).

Cách nạp lại:

```bash
python scripts/import_corpus.py --email ban@example.com --password "..." \
    --documents evaluation/datasets/corpus/solar-system \
    --dataset evaluation/datasets/solar_system_cases.json --name "Hệ Mặt Trời"
```

## Dataset "Các hành tinh"

`evaluation/datasets/planet_cases.json` có 59 câu: 48 câu có đáp án (gồm câu so sánh nhiều hành tinh, câu có số liệu mâu thuẫn và câu tóm tắt) và 11 câu không có đáp án. Mỗi câu trích đã được kiểm tra bằng script là khớp nguyên văn và chỉ xuất hiện một lần. **Do AI soạn và rà soát, chưa có người đọc độc lập.**

Dataset này cần cả 15 bài. Nạp cả hai thư mục bằng cùng một tài khoản:

```bash
python scripts/import_corpus.py --email ban@example.com --password "..." \
    --documents evaluation/datasets/corpus/solar-system evaluation/datasets/corpus/planets \
    --dataset evaluation/datasets/planet_cases.json --name "Các hành tinh"
```

## Tài liệu mẫu trong repo (chỉ để thử, không phải corpus thật)

| Tên file | Nguồn | Ghi chú |
|----------|-------|---------|
| `backend/tests/fixtures/vi_two_pages.pdf` | Do AI tạo bằng thư viện PDF với font Arial, nội dung giả định | 2 trang, dùng cho test và cho dataset mẫu `evaluation/datasets/sample_cases_vi_two_pages.json` |

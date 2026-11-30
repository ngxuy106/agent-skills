# Tham Chiếu Chi Tiết: Auto-Router, Chế Độ Dịch & Xử Lý Sự Cố (v4.0)

## 1. Quy tắc Auto-Router (`pdf_analyzer.py`)

Hệ thống lấy mẫu tối đa 12 trang phân bố đều trong phạm vi `--pages` để đo 3 chỉ số:
- `two_column_ratio`: tỷ lệ trang có 2 cột rõ rệt ở vùng thân trang.
- `math_density`: tỷ lệ ký tự thuộc font toán (`cmmi`, `cmsy`, `Cambria Math`, `STIX`...) hoặc mật độ ký tự toán học Unicode (`∑`, `∫`, `≥`, `α`, ...).
- `scanned_ratio`: tỷ lệ trang mẫu có `< 40` ký tự text lớp vector.

### Ngưỡng định tuyến khi `--engine auto`
| Điều kiện phát hiện | Engine được chọn | Lý do |
| :--- | :--- | :--- |
| `math_density >= 12%` | **Layout (`layout`)** | Tài liệu dày đặc công thức toán học, cần bảo toàn nguyên vị trí công thức. |
| `two_column_ratio >= 45%` và `math_density >= 4%` | **Layout (`layout`)** | Bài báo khoa học (IEEE/ACM/arXiv) 2 cột kèm công thức toán. |
| `two_column_ratio >= 60%` và `selected_pages <= 40` | **Layout (`layout`)** | Bài báo 2 cột ngắn/trung bình ưu tiên giữ bố cục nguyên bản. |
| Các trường hợp còn lại (giáo trình, tài liệu 1 cột, sách kỹ thuật dài) | **Rebuilder (`rebuilder`)** | Tránh tràn chữ tiếng Việt trên khung PDF hẹp; cho phép biên tập trong `.docx`. |

---

## 2. So sánh 3 Chế Độ Dịch (`--mode`)

| Chế độ | Dịch vụ mặc định | Chi phí API | Phù hợp cho |
| :--- | :--- | :--- | :--- |
| `fast` (mặc định) | `bing` (hỗ trợ `--service google`) | 1 lần Gemini lọc từ điển + dịch nội dung miễn phí | Giáo trình, sách kỹ thuật dày 50–1000 trang |
| `academic` | `gemini` | Tốn token Gemini theo nội dung | Bài báo 5–30 trang yêu cầu văn phong học thuật chuẩn xác |
| `refined` | `gemini` + `--glossary-mode first` | Tốn token Gemini theo nội dung | Tài liệu quan trọng cần câu văn tự nhiên, mượt mà nhất |

---

## 3. So sánh Chế Độ Chú Giải Thuật Ngữ (`--glossary-mode`)

- `first` *(mặc định)*: Lần xuất hiện đầu tiên trong **mỗi chương** ghi dạng `System call (Lời gọi hệ thống)`; các lần sau trong cùng chương chỉ ghi `Lời gọi hệ thống` giúp câu văn mạch lạc, không bị nặng mắt.
- `all`: Mọi lần xuất hiện đều ghi đầy đủ `System call (Lời gọi hệ thống)` (tương thích hành vi v3.0).

---

## 4. Xử lý sự cố thường gặp

| Triệu chứng | Nguyên nhân | Cách khắc phục |
| :--- | :--- | :--- |
| `scanned_ratio >= 50%` | PDF là ảnh scan chưa có lớp text | Chạy OCR trước (hoặc dùng nhánh `layout` với `--layout-backend babeldoc`), vì `rebuilder` cần text vector. |
| `WARN: Chỉ có tệp DOCX` | Máy không có MS Word COM và chưa cài `soffice` (LibreOffice) | Mở file `*_TiengViet.docx` bằng Word/LibreOffice để xuất PDF thủ công, hoặc cài LibreOffice vào `PATH`. |
| `FAIL: Phát hiện placeholder rò rỉ` | Engine dịch tự động làm hỏng ký tự `__GLOSS_...__` | Chạy lại với `--no-cache --service google` hoặc `--mode academic` (`gemini`). |
| Muốn chỉnh lại 2–3 thuật ngữ rồi dịch lại nhanh | Đã có SQLite cache `.translator_cache.sqlite` | Sửa `*_glossary.csv` / `*_glossary.json` rồi chạy lại với `--skip-glossary`; các đoạn không đổi từ điển được nạp từ cache. |

---

## 5. Quy Chuẩn Xử Lý Sách Toán / Thuật Toán Type-3 (`CLRS` / `MIT Press`)

Các giáo trình kinh điển như *Introduction to Algorithms (CLRS)* mã hóa biến và toán tử (`=`, `+`, `≤`, `–`, `…`) bằng font Type-3 tùy biến (`Unnamed-T3`) và ligature Times-Roman (`û`→`fi`, `4` giữa chữ→`—`). Pipeline `rebuilder` áp dụng tự động:
1. **Sửa CMap theo span & dòng:** Chuẩn hóa toán tử Type-3, ngoặc vuông `p[1:n]`, lời gọi hàm có khoảng trắng (`T .n/` → `T(n)`, `CUT-ROD.p; n/` → `CUT-ROD(p, n)`), và dãy chỉ số `;` → `,`.
2. **Gộp cụm & Tỷ lệ 1:1:** Các block công thức chồng lấn theo hàng hoặc tiêu đề+thân giả mã (`gap_y < 14pt`) được gộp thành 1 khung union duy nhất, cắt ở `250 DPI` với padding dọc `0.5pt`, giữ nguyên tỷ lệ vật lý `width_pt / 72` trong DOCX (không phóng đại các mảnh hẹp).
3. **Khớp chú thích theo hướng & Fallback bảng không khung:** `Figure/Hình` ưu tiên tìm chú thích phía dưới; `Table/Bảng` ưu tiên phía trên. Chú thích mồ côi chưa ghép hình sẽ tự neo và cắt vùng bảng không kẻ khung ngay phía trên nó.
4. **Chuẩn hóa thuật ngữ ngữ cảnh thuật toán:** Tự động chỉnh `"cuộc gọi đệ quy/tại gốc"` → `"lời gọi ..."`, `"thuật ngữ T(...)"` → `"số hạng T(...)"`, `"không cắt giảm"` → `"không cắt"`.

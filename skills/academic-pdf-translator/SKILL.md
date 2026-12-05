---
name: academic-pdf-translator
description: Dịch tài liệu PDF học thuật, bài báo khoa học và giáo trình kỹ thuật Anh–Việt theo kiến trúc 2 nhánh (Clean Document Rebuilder DOCX/PDF và Layout Engine BabelDOC/pdf2zh), bảo toàn công thức, bảng biểu, hình ảnh và từ điển thuật ngữ song ngữ. Kích hoạt khi dịch PDF hoặc gọi /academic-pdf-translator, /translate-pdf.
---

# Academic PDF Translator v4.0 (Dual-Engine Hybrid)

Kỹ năng dịch PDF học thuật kết hợp **Auto-Router thông minh**: tự chọn giữa tái tạo `.docx`/`.pdf` sạch (cho giáo trình dài) và giữ nguyên layout 2 cột + công thức toán bằng `BabelDOC`/`pdf2zh` (cho bài báo khoa học).

---

## Kiến Trúc 2 Nhánh Thống Nhất

```mermaid
flowchart TD
    classDef in fill:#1e293b,stroke:#38bdf8,stroke-width:2px,color:#f1f5f9;
    classDef proc fill:#332a15,stroke:#f59e0b,stroke-width:2px,color:#fef3c7;
    classDef dec fill:#3b181e,stroke:#f43f5e,stroke-width:2px,color:#ffe4e6;
    classDef out fill:#143324,stroke:#10b981,stroke-width:2px,color:#d1fae5;

    A["PDF Gốc + EXTEND.md"]:::in --> B["Auto-Router (pdf_analyzer.py)<br>Đo 2-cột, mật độ toán, scan"]:::proc
    B --> C["Giai đoạn 1: Glossary Extractor<br>Lấy mẫu đều + gộp từ điển tùy chỉnh"]:::proc
    C --> D{"Chọn Engine<br>(auto / rebuilder / layout)"}:::dec
    D -->|"Giáo trình / 1 cột<br>(Nhánh A: Rebuilder)"| E["Bóc cấu trúc + SQLite Cache<br>Mở ngoặc lần đầu + Bảng Word thật"]:::proc
    D -->|"Bài báo 2 cột / Nhiều toán<br>(Nhánh B: Layout)"| F["BabelDOC / pdf2zh<br>Bảo toàn công thức & bố cục gốc"]:::proc
    E --> G["&lt;name&gt;_TiengViet.docx + .pdf"]:::out
    F --> H["&lt;name&gt;_TiengViet.pdf (+SongNgu tùy chọn)"]:::out
    G --> I["Giai đoạn 3: Validator<br>Kiểm tra token rò rỉ, fallback, dấu TV"]:::proc
    H --> I
```

---

## 1. Cách Sử Dụng Nhanh

```powershell
python "C:\Users\PC\.gemini\config\skills\academic-pdf-translator\scripts\cli.py" --pdf "<đường_dẫn_file.pdf>" [tùy_chọn]
```

### Các tùy chọn chính
- `--engine auto|rebuilder|layout`: Tự động định tuyến (mặc định `auto`), ép dùng DOCX Rebuilder (`rebuilder`), hoặc ép dùng BabelDOC/pdf2zh (`layout`).
- `--mode fast|academic|refined`: `fast` dùng MT miễn phí (`bing`/`google`); `academic` & `refined` mặc định dùng `gemini`.
- `--service bing|google|gemini|ollama`: Ghi đè dịch vụ dịch thuật.
- `--pages "1-20"`: Phạm vi trang cần dịch (vd: `1-5,10-20`).
- `--subject "Tên môn/chuyên ngành"`: Gợi ý chuyên ngành khi trích từ điển.
- `--glossary "<file.json|csv>"`: Nạp và ưu tiên từ điển cá nhân; `--skip-glossary` để dùng lại từ điển đã có.
- `--glossary-mode first|all`: `first` (mặc định) chỉ mở ngoặc song ngữ `Term (Tiếng Việt)` ở lần đầu mỗi chương; `all` mở ngoặc mọi nơi.
- `--no-cache`: Bỏ qua bộ nhớ đệm SQLite; `--keep-dual`: giữ thêm bản song ngữ ở nhánh `layout`; `--analyze-only`: chỉ kiểm tra cấu trúc PDF.

Chi tiết ngưỡng Auto-Router, bảng so sánh chế độ và cấu hình `EXTEND.md`: xem [`references/workflow-and-modes.md`](references/workflow-and-modes.md) và [`references/extend-template.md`](references/extend-template.md).

---

## 2. Cấu Trúc Mã Nguồn

| Tệp tin | Vai trò |
| :--- | :--- |
| [`scripts/cli.py`](scripts/cli.py) | Nhạc trưởng điều phối: đọc `EXTEND.md`, Auto-Router, Giai đoạn 1–3 |
| [`scripts/pdf_analyzer.py`](scripts/pdf_analyzer.py) | Đo số cột, mật độ công thức toán, tỷ lệ trang scan |
| [`scripts/extract_glossary.py`](scripts/extract_glossary.py) | Lấy mẫu đều xuyên trang, trích 15–25 thuật ngữ cơ chế sâu (JSON/CSV) |
| [`scripts/translation_cache.py`](scripts/translation_cache.py) | SQLite cache thread-safe + Factory cho `bing`/`google`/`gemini`/`ollama` |
| [`scripts/pdf_extractor.py`](scripts/pdf_extractor.py) | Bóc tách tổng quát: header/footer động, 2 cột, vector clustering, ảnh, bảng, code monospace, math |
| [`scripts/doc_rebuilder.py`](scripts/doc_rebuilder.py) | Nhánh A: bảo vệ math/code, khóa thuật ngữ, dựng DOCX + phụ lục, xuất PDF |
| [`scripts/layout_engine.py`](scripts/layout_engine.py) | Nhánh B: bọc `pdf2zh`/`babeldoc`, tiêm glossary prompt, xuất PDF đơn sạch |
| [`scripts/validator.py`](scripts/validator.py) | Cổng kiểm định tự động đầu ra (`PASS` / `WARN` / `FAIL`) |

---

## 3. Bước Kiểm Chứng Bắt Buộc (Validation)

Sau khi chạy lệnh dịch, AI **bắt buộc** đối soát kết quả từ `validator.py` và kiểm tra trực quan trước khi báo hoàn thành cho người dùng:
1. Kiểm tra verdict phải là `PASS` hoặc `WARN` (nếu `FAIL` phải báo rõ nguyên nhân và khắc phục).
2. Xác nhận `leaked_tokens == 0`, `double_caption_count == 0` (không lặp `"Hình: Hình"`), và `cmap_func_leaks == 0` (không sót `T .n/`).
3. Xác nhận `fallback_rate <= 25%` (nếu cao, thông báo rõ số khối bị giữ nguyên gốc do lỗi dịch vụ).
4. Kiểm tra đường dẫn tệp đầu ra (`<tên>_TiengViet.docx` / `<tên>_TiengViet.pdf`) tồn tại và dung lượng > 0 byte.
5. **Kiểm tra trực quan (Visual Spot-Check):** Với tài liệu có công thức toán, sơ đồ hoặc bảng biểu, render 2–3 trang đại diện sang PNG (150 DPI) vào thư mục scratch và kiểm tra trực tiếp bằng `read_file` để chắc chắn công thức không bị vỡ mảnh/phóng đại sai tỷ lệ, bảng không bị bẹt và chú thích khớp đúng hình.

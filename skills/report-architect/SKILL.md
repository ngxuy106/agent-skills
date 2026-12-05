---
name: report-architect
description: >-
  Chuyên gia thiết kế báo cáo kỹ thuật, đồ án, báo cáo Lab và tài liệu chuyên môn định dạng
  Word (.docx) + PDF vector với giọng văn tự nhiên giống con người (khử văn AI Việt–Anh).
  Tự động dựng trang bìa, mục lục TOC, đánh số trang, bảng biểu, khối code, sơ đồ và kiểm định
  chất lượng văn phong lẫn bố cục. Kích hoạt khi viết/sửa báo cáo hoặc gọi /report-architect.
---

# Report Architect v2.0 — Báo Cáo Chuẩn Mực & Giọng Văn Người Thật

Kết hợp dựng tài liệu Word/PDF học thuật (`Heading` styles, Mục lục tự động, Header/Footer số trang, bảng biểu, khối code) với quy trình biên tập **Anti-AI Slop** kế thừa từ `blader/humanizer` (MIT) và `daleseo/korean-skills` (MIT).

---

## Quy Trình 4 Bước Thực Thi

```mermaid
flowchart TD
    classDef in fill:#1e293b,stroke:#38bdf8,stroke-width:2px,color:#f1f5f9;
    classDef proc fill:#332a15,stroke:#f59e0b,stroke-width:2px,color:#fef3c7;
    classDef dec fill:#3b181e,stroke:#f43f5e,stroke-width:2px,color:#ffe4e6;
    classDef out fill:#143324,stroke:#10b981,stroke-width:2px,color:#d1fae5;

    A["1. Yêu cầu + Số liệu thô<br>+ Chọn Voice (student/engineer)"]:::in --> B["2. Dựng khung & Viết nội dung<br>Grounding rõ, thiếu số ghi [ ]"]:::proc
    B --> C["3. Biên tập Humanizer Việt–Anh<br>references/humanizer-vn.md + slop_checker.py"]:::dec
    C --> D["4. Sinh DOCX (Word Styles, TOC, Code)<br>scripts/docx_builder.py"]:::proc
    D --> E["5. Xuất PDF + Ảnh kiểm tra<br>pdf_exporter.py + preview.py"]:::out
```

---

## 1. Nguyên Tắc & Chuẩn Trình Bày Mặc Định

1. **Chuẩn hình thức trường học / doanh nghiệp (không màu mè):**
   - **Font & Cỡ chữ:** `Times New Roman`, cỡ chữ nội dung `14 pt`, giãn dòng `1.3`, căn đều hai bên (`Justify`).
   - **Khổ giấy & Căn lề A4:** Trái `3.0 cm` (chừa đóng gáy) — Phải `2.0 cm` — Trên `2.0 cm` — Dưới `2.0 cm`.
   - **Tông màu in ấn nghiêm túc:** Chữ đen thuần (`#000000`), tiêu đề đen đậm (`Heading 1: 16pt`, `Heading 2: 14pt`, `Heading 3: 14pt đậm nghiêng`), bảng kẻ viền xám mỏng với nền tiêu đề xám nhạt (`#EAEAEA`), hộp ghi chú/khối code nền xám nhẹ tiết kiệm mực in.
2. **Giọng văn người thật (Zero AI-Slop):** Trước khi xuất `.docx`, **bắt buộc** áp dụng [`references/humanizer-vn.md`](references/humanizer-vn.md) cùng hồ sơ giọng văn trong [`references/voice-profiles.md`](references/voice-profiles.md) (`student` mặc định cho Lab/đồ án; `engineer` cho báo cáo kỹ thuật/trade-offs; ưu tiên đọc `EXTEND.md` nếu có).
3. **Không bịa dữ liệu (Ready-to-Fill Skeleton):** Số liệu, ảnh đo, log chưa có thực tế phải để placeholder `[ ]` hoặc `[VALUE]`. Bảo toàn 100% số liệu thật, code, công thức và trích dẫn khi biên tập lại câu chữ.
4. **Cấu trúc Word học thuật chuẩn & Song song DOCX + PDF:** Dùng `Heading 1/2/3` chuẩn của Word cho Mục lục tự động (`add_toc`), đánh số trang Header/Footer (`enable_header_footer`), xuất cả `.docx` (chỉnh sửa) và `.pdf` (in/nộp).

---

## 2. Bộ Công Cụ Scripts

### A. Tạo báo cáo DOCX chuẩn v2.1 ([`scripts/docx_builder.py`](scripts/docx_builder.py))
```python
import sys
sys.path.insert(0, r"C:\Users\PC\.gemini\config\skills\report-architect\scripts")
from docx_builder import ReportBuilder

builder = ReportBuilder()  # Mặc định: Times New Roman 14pt, A4 lề 3-2-2-2 cm, đơn sắc
builder.enable_header_footer(header_text="Báo cáo Kỹ thuật - [Tên đề tài]", show_page_numbers=True)
builder.add_cover_page(title="TÊN BÁO CÁO", subtitle="Phụ đề", author="[Tác giả]", org="[Trường / Công ty]", date="11/2026")
builder.add_toc("MỤC LỤC")

builder.add_heading_1("1. TỔNG QUAN & KẾT QUẢ CHÍNH")
builder.add_paragraph("Đoạn văn tự nhiên, đi thẳng vào vấn đề và số liệu đo được...")
builder.add_code_block("HAL_UART_Transmit(&huart1, buf, len, 100);", caption="Đoạn mã 1.1: Truyền UART")
builder.add_table(["Thông số", "Giá trị", "Đơn vị"], [["Độ trễ", "1.8", "ms"]], caption="Bảng 1.1: Kết quả đo")
builder.add_callout("Nhận xét kỹ thuật ngắn gọn.", "LƯU Ý ĐO ĐẠC")
builder.add_references(["STMicroelectronics, RM0008 Reference Manual."])
builder.save("output_report.docx")
```

### B. Kiểm tra mùi AI, Xuất PDF & Render Ảnh Kiểm Tra
```powershell
python "C:\Users\PC\.gemini\config\skills\report-architect\scripts\slop_checker.py" output_report.docx
python "C:\Users\PC\.gemini\config\skills\report-architect\scripts\pdf_exporter.py" output_report.docx output_report.pdf
python "C:\Users\PC\.gemini\config\skills\report-architect\scripts\preview.py" output_report.pdf
```

---

## 3. Tài Liệu Tham Chiếu & Kiểm Chứng Bắt Buộc

- Quy tắc khử văn AI Việt–Anh: [`references/humanizer-vn.md`](references/humanizer-vn.md)
- Giọng văn `student` / `engineer` & mẫu `EXTEND.md`: [`references/voice-profiles.md`](references/voice-profiles.md)
- Khung sườn mẫu Lab / Đồ án / Kỹ thuật: [`references/templates.md`](references/templates.md)
- Nhập số liệu Excel/CSV (`openpyxl`), vẽ biểu đồ 300 DPI đơn sắc (`matplotlib`) và chuyển báo cáo sang Slide `.pptx` (`python-pptx`) khi được yêu cầu: [`references/data-and-slides.md`](references/data-and-slides.md)

**Checklist kiểm chứng trước khi bàn giao:**
1. Chạy `slop_checker.py` đạt `CLEAN` (`s1_count == 0`, không còn sáo ngữ AI hay lặp `"Hình: Hình"`).
2. Xuất PDF thành công (`pdf_exporter.py`), kiểm tra số trang và mục lục đã cập nhật.
3. Chạy `preview.py` và mở 2–3 ảnh trang đại diện bằng `read_file` để xác nhận không lệch bảng, không rớt tiêu đề cuối trang, không có trang trắng thừa.

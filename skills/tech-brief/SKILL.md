---
name: tech-brief
description: >-
  Tổng hợp bản tin xu thế công nghệ hằng ngày (Edge AI, AI, Vi điều khiển/Nhúng,
  Thiết kế PCB, Bán dẫn) bằng tiếng Việt từ nguồn RSS/Atom/API mở, xuất HTML tự
  chứa và ghi chú Obsidian. Kích hoạt khi gọi /tech-brief hoặc khi người dùng yêu
  cầu cập nhật bản tin công nghệ, xu thế meta AI/nhúng hằng ngày.
---

# Tech Brief — Trợ lý Tổng hợp Bản tin Công nghệ & Edge AI (`/tech-brief`)

Quy trình 4 bước biến dữ liệu thô đã lọc từ `scripts/tech_brief.py` (Python 3.12 stdlib-only, 0 dependency ngoài) thành bản tin phân tích xu thế tiếng Việt có chiều sâu kỹ thuật, chi phí 0 đồng.

> **Đường dẫn mặc định (Portable):**
> - Thư mục dữ liệu & HTML đầu ra: `$TECH_BRIEF_DATA_DIR` (mặc định: `.workspace/tech_brief/` tại thư mục làm việc hiện tại).
> - Thư mục xuất Obsidian: truyền `--obsidian-dir "<đường_dẫn_vault>/Tech Briefs"` hoặc đặt biến môi trường `TECH_BRIEF_OBSIDIAN_DIR` (mặc định: `.workspace/tech_brief/obsidian_export/Tech Briefs`).

## Giao diện đọc tin

Khi thiết kế hoặc điều chỉnh HTML, dùng skill `uidesign` nếu có, ưu tiên bản Gemini tại `~/.gemini/config/skills/uidesign/SKILL.md` và mẫu Bản tin nhanh. Giữ mẫu HTML chạy độc lập khi máy chưa cài skill thiết kế. Chọn xu thế để đọc tóm tắt, chọn chuyên mục để lọc dòng tin. Số thứ tự theo thứ tự biên tập, không phải điểm xếp hạng. Kiểm tra tiêu đề dài, chuyển kỳ, đọc nhanh và giao diện hẹp sau khi đổi template. Khi cập nhật tin thường ngày chỉ cần render bằng mẫu hiện có.

## Trọng tâm biên tập

- Khi đủ nguồn, hướng tới 15 bài gồm 3 về thiết kế mạch và PCB, 2 về MCU, 2 về Embedded, 3 về Edge AI, 3 về AI và 2 về bán dẫn hoặc công nghệ mới. MCU và Embedded cùng dùng `embedded_mcu`, phân biệt qua tags `mcu` và `embedded`. Thiếu tin tốt thì chuyển chỗ cho nhóm khác và nêu khoảng trống. Không lặp sự kiện để đủ số lượng.
- Ưu tiên PCB có sơ đồ, thiết kế nguồn, layout, trở kháng, EMC, DFM, KiCad và Altium. MCU tập trung ngoại vi, ESP32, STM32 và chip mới. Embedded chú trọng firmware, RTOS, driver, embedded Linux và debug. Edge AI cần căn cứ triển khai trên thiết bị, bộ nhớ, độ trễ hoặc năng lượng. Không coi mọi suy luận GPU là Edge AI.
- Trong tổng số bài, chọn 1–3 tin hãng có tác động rõ nếu có. Ví dụ chip, SDK, mô hình, công cụ EDA hoặc thay đổi hệ sinh thái từ ST, Espressif, Siemens, NVIDIA, Google, OpenAI, AWS. Ưu tiên nhiều hãng. Thêm tag `tin-hang` để lọc trong HTML. Tin hãng vẫn thuộc chuyên mục kỹ thuật tương ứng.
- Khi có bằng chứng, đưa một xu thế tăng trưởng vào phần nổi bật. Nêu các tín hiệu cụ thể, thời gian và lý do quan trọng với dự án thực tế. Chỉ dùng `high` khi ít nhất hai nguồn độc lập cùng xác nhận. Bài đăng lại và thông cáo cùng hãng chỉ tính là một nguồn. Điểm ưu tiên và tên hãng không chứng minh mức độ phổ biến. Không kết luận tăng trưởng theo thời gian nếu thiếu dữ liệu đối chiếu.
- Đối chiếu chuyên mục bằng tiêu đề và tóm tắt trước khi chọn. Bỏ bài quảng cáo, tin ngoài ngành, bản CI tự động và gộp bài cùng sự kiện. Khi nguồn lỗi hoặc tóm tắt thiếu, nói rõ giới hạn, không tự thêm số liệu.

## Quy trình thực hiện

### Bước 1: Thu thập & Lọc ứng viên mới
Chạy lệnh lấy tin từ thư mục skill (thay `<SKILL_DIR>` bằng đường dẫn tới thư mục chứa `SKILL.md` này):
```bash
python "<SKILL_DIR>/scripts/tech_brief.py" fetch
```
Kiểm tra nhanh dòng tóm tắt đầu ra (`ok / 304 / failed`, số ứng viên và dung lượng `<= 25000` bytes).

### Bước 2: Đọc gói ứng viên gọn nhẹ
Đọc file `.workspace/tech_brief/raw_candidates.json` (và `.workspace/tech_brief/source_health.json` nếu cần lưu ý nguồn lỗi). Tuyệt đối không tự ý bịa URL hoặc gộp thông tin ngoài dữ liệu thực tế trong `raw_candidates.json`.

### Bước 3: Biên tập bản tin tiếng Việt (`brief_YYYY-MM-DD.json`)
Tổng hợp từ `raw_candidates.json` thành file `.workspace/tech_brief/brief_YYYY-MM-DD.json` chuẩn `schema_version: 1`:
- **`meta_trends` (3–5 xu thế):** Rút ra các dịch chuyển kỹ thuật nổi bật xuyên suốt nhiều nguồn (ưu tiên tác động tới thiết kế mạch, MCU, firmware, AI và Edge AI), dùng `domains` hợp lệ (`edge_ai`, `ai_core`, `embedded_mcu`, `pcb_hw`, `silicon_tech`) và `signal_level` (`high` | `medium` | `emerging`).
- **`items` (12–18 mục giá trị nhất):**
  - Giữ **nguyên văn** `id`, `url` (và `discussion_url`, `image_url` nếu có) từ `raw_candidates.json`.
  - Chọn `domain` chính xác nhất cho từng bài (`edge_ai`, `ai_core`, `embedded_mcu`, `pcb_hw`, `silicon_tech`).
  - Viết `summary_vi` súc tích (1–2 câu rõ cơ chế/con số kỹ thuật) và `why_it_matters_vi` (tác động thực tế tới kỹ sư Edge AI / nhúng / phần cứng).

### Bước 4: Kiểm định, Kết xuất & Mở xem (Validation)
Chạy tuần tự 3 lệnh sau để kiểm tra schema + URL chống ảo giác, xuất HTML tự chứa + Obsidian Markdown, và mở trình duyệt:
```bash
python "<SKILL_DIR>/scripts/tech_brief.py" validate .workspace/tech_brief/brief_YYYY-MM-DD.json
python "<SKILL_DIR>/scripts/tech_brief.py" render --date YYYY-MM-DD --obsidian
python "<SKILL_DIR>/scripts/tech_brief.py" open
```
*(Nếu muốn xuất vào Obsidian Vault cụ thể, thêm `--obsidian-dir "<Vault>/Tech Briefs"` vào lệnh `render`.)*

## Kiểm chứng (Validation)
- `validate` trả về Exit Code `0` và báo `Validated brief saved` (xác nhận 100% URL tồn tại nguyên văn trong `raw_candidates.json`).
- Mở `.workspace/tech_brief/doc_tin.html` để xem giao diện đọc bản tin (Light/Dark Mode, theo dõi tiến độ đọc, bookmark, phím tắt `/ j k m b d h ?`).
- Kiểm tra kho Obsidian đích gồm: `00 - Trung tâm Bản tin Công nghệ (MOC).md`, `00 - Kho Bản tin Công nghệ.base`, nhật ký ngày `01 - Nhật ký theo ngày/YYYY/YYYY-MM/` và 5 trang tổng hợp `02 - Lưu trữ theo Chuyên mục/`.

# Hồ Sơ Giọng Văn & Tư Duy Định Hình Báo Cáo (Voice Profiles)

> *Tham khảo nguyên lý grounding & cấu trúc theo từng khối từ `mattpocock/skills/writing-shape` và phong cách tài liệu kỹ thuật trực diện từ `vercel-labs/agent-browser/technical-writer`.*

---

## 1. Chọn Giọng Văn Phù Hợp Từng Loại Báo Cáo

### Preset 1: `student` — Sinh viên kỹ thuật đại học *(Mặc định cho Lab, BTL, Đồ án)*
- **Đối tượng đọc:** Giảng viên hướng dẫn, trợ giảng chấm Lab/đồ án.
- **Đặc trưng câu chữ:**
  - Kể lại trung thực quá trình làm thực tế: đấu nối mạch, cấu hình thanh ghi/môi trường, gặp lỗi gì khi chạy thật và đã sửa bằng cách nào.
  - Đi thẳng vào bảng số liệu đo, dạng sóng/log thu được và phân tích sai số giữa lý thuyết với thực nghiệm (ví dụ: sai số do nội trở dây đo, trôi clock nội HSI).
  - Xưng hô thống nhất theo chuẩn bài nộp (*"nhóm thực hiện"*, *"em"*, hoặc ngôi thứ ba khách quan *"thí nghiệm cho thấy..."*), tránh văn quảng cáo hoa mỹ.
  - Khi chưa có ảnh chụp mạch, oscilloscope hoặc số đo thật → giữ nguyên `[Chèn ảnh đo thực tế]` / `[VALUE]` trong bảng, **không tự bịa số liệu**.

### Preset 2: `engineer` — Kỹ sư / Tech Lead *(Báo cáo kỹ thuật, Thiết kế hệ thống, RFC)*
- **Đối tượng đọc:** Tech Lead, đồng nghiệp kỹ sư, quản lý dự án.
- **Đặc trưng câu chữ:**
  - **BLUF (Bottom Line Up Front):** Đặt kết luận, quyết định kiến trúc hoặc kết quả benchmark ngay ở đoạn đầu.
  - Nêu rõ **đánh đổi kỹ thuật (trade-offs):** chọn phương án A vì lợi gì (Flash, RAM, độ trễ, chi phí BOM) và chấp nhận nhược điểm gì so với phương án B.
  - Chỉ rõ điều kiện đo benchmark (compiler flags, MCU clock, nhiệt độ/tải thử nghiệm) và các giới hạn chưa xử lý.

---

## 2. Tư Duy Định Hình Bài Viết (Shaping & Grounding)

1. **Grounding khái niệm:** Không dùng từ viết tắt hay cơ chế nội bộ (`DMA`, `FreeRTOS Task Notification`, `Kalman gain`) để lập luận trước khi giải thích ngắn hoặc định nghĩa nó ở đoạn/bảng phía trên.
2. **Chọn đúng hình thức cho từng khối thông tin:**
   - Lập luận nguyên nhân–kết quả → **Đoạn văn ngắn** (3–5 câu, xen nhịp ngắn/dài).
   - Thông số linh kiện, kết quả đo nhiều lần, so sánh 2 phương án → **Bảng biểu** (`add_table`).
   - Cấu hình thanh ghi, lệnh terminal, hàm xử lý chính → **Khối code** (`add_code_block`).
   - Cảnh báo hỏng phần cứng / lỗi hay gặp → **Callout box** (`add_callout`, tối đa 1–2 hộp mỗi chương).
3. **Không biến báo cáo thành tường gạch đầu dòng:** Chỉ dùng danh sách bullet cho tập hợp rời rạc thực sự; phần phân tích kết quả phải viết thành đoạn văn mạch lạc.

---

## 3. Cá Nhân Hóa Giọng Văn Riêng (`EXTEND.md`)

Nếu muốn báo cáo giống hệt cách hành văn cá nhân của bạn, tạo tệp `EXTEND.md` tại một trong hai vị trí (ưu tiên theo thứ tự):
1. Theo dự án: `<thư_mục_dự_án>/.agents/report-architect/EXTEND.md`
2. Toàn cục: `~/.gemini/config/skills/report-architect/EXTEND.md` (hoặc `<SKILL_DIR>/EXTEND.md`)

Mẫu nội dung `EXTEND.md`:
```markdown
---
default_voice: student
font: "Times New Roman"
font_size: 14
margins_cm: [2.0, 2.0, 3.0, 2.0]   # Trên, Dưới, Trái, Phải
line_spacing: 1.3
theme: monochrome                  # Đen/xám trang trọng chuẩn trường học & công ty
author: "[Họ và tên]"
org: "[Khoa / Trường Đại học / Công ty]"
pronoun: "nhóm thực hiện"          # hoặc "em" / "tác giả"
---

## Đoạn văn mẫu để AI học nhịp câu & từ vựng
"[Dán 1–2 đoạn văn do chính bạn viết từ một báo cáo cũ ưng ý vào đây. AI sẽ bắt chước độ dài câu, cách ngắt đoạn và cách dùng thuật ngữ của bạn.]"
```

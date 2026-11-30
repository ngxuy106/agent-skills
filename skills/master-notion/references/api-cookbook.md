# 📖 Notion API & Automation Cookbook (Từ Makenotion & Community)

Tài liệu này đúc kết các quy chuẩn kỹ thuật hàng đầu từ kho lưu trữ chính thức của Notion (`makenotion/skills`, `makenotion/notion-cookbook`) và cộng đồng (`ramnes/notion-sdk-py`, `suekou/mcp-notion-server`).

---

## 🔍 1. Kỷ Luật "Tra Cứu Trước Khi Thao Tác" (Look Things Up First)

Trích xuất từ triết lý của Notion CLI (`ntn`):
- **Không bao giờ đoán mò ID:** Trước khi đọc hoặc ghi vào trang/database, AI bắt buộc phải gọi `API-post-search` để lấy chính xác `page_id` hoặc `database_id`.
- **Đọc lại trước khi ghi (Read-before-Write):** Dùng `API-retrieve-page-markdown` để kiểm tra cấu trúc hiện có, tránh xóa nhầm hoặc làm xáo trộn các khối nội dung của người dùng.

---

## 🧱 2. Hàng Rào Giới Hạn & Phân Đoạn (Limits & Chunking)

Khi tương tác với Notion API qua MCP hoặc Scripts:
1. **Giới hạn 2,000 ký tự / rich_text block:** Mọi chuỗi văn bản vượt quá 2,000 ký tự phải tự động cắt thành nhiều đoạn `rich_text` liên tiếp.
2. **Giới hạn 100 blocks / request:** Khi tạo hoặc nối nhiều blocks (`append-block-children`), bắt buộc chia theo từng mảng (batch) 100 blocks để tránh lỗi mã `400 Bad Request`.
3. **Phân trang (Pagination) an toàn:** Khi duyệt danh sách lớn, luôn kiểm tra `has_more == true` và truyền tiếp `start_cursor` vào request kế tiếp.

---

## 🔄 3. Mẫu Thiết Kế Quan Hệ Hai Chiều (2-Way Relations & Rollups)

Theo chuẩn `makenotion/notion-cookbook`:
- **Quan hệ 2 chiều rõ nghĩa:**
  - Bảng Cha (`Projects`): Đặt tên thuộc tính `📋 Tasks (Danh sách việc con)`.
  - Bảng Con (`Tasks`): Đặt tên thuộc tính `🎯 Project (Thuộc dự án cha)`.
- **Tự động đo tiến độ (Rollup Progress):**
  - Thuộc tính Rollup trỏ tới cột `Checkbox` của bảng con.
  - Chọn phép tính: `Percent checked` (hiển thị dưới dạng thanh progress bar màu xanh).

---

## 🐙 4. Đồng Bộ Hóa GitHub ➔ Notion (Auto-Sync Patterns)

Mô hình theo dõi đồ án & mã nguồn kỹ thuật:
- **Tạo bảng Dev Log trong Notion:**
  - Cột 1: `Commit Hash / PR ID` (URL trỏ thẳng tới GitHub).
  - Cột 2: `Phân hệ / Module` (Tag: `01_Embedded`, `02_Systems`, ...).
  - Cột 3: `Trạng thái` (Select: `Đang làm`, `Test Pass`, `Đã merge`).
  - Cột 4: `Ghi chú kỹ thuật` (Markdown tóm tắt).
- Tránh trùng lặp: Dùng URL GitHub làm khóa chính kiểm tra tồn tại trước khi tạo dòng mới.

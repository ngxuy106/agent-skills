# ⚡ Notion MCP Action Playbooks & Anti-Timeout Engine
*Đúc kết từ `makenotion/cursor-notion-plugin`, `makenotion/skills` (`notion-cli`), và `suekou/mcp-notion-server`.*

Tài liệu này là chỉ dẫn thực thi tối hậu giúp AI Agent tương tác với Notion MCP mà **không bao giờ bị lỗi validation, không bao giờ bị timeout 3 phút, và không bao giờ để lọt bất kỳ lỗi hiển thị nào cho người dùng**.

---

## 🛑 BẢNG TRA CỨU CÚ PHÁP CHUẨN CỦA NOTION MCP SERVER

### 1. `API-update-page-markdown` (Cập nhật Markdown)
> ⚠️ **BẪY CHÍ MẠNG GÂY LỖI 400:** Luôn bắt buộc phải có thuộc tính `"type"`. Nếu thiếu `"type"`, API sẽ lập tức báo `body failed validation: body.type should be defined`.
> ⚠️ **BẪY CHÍ MẠNG GÂY TIMEOUT 3 PHÚT:** Tuyệt đối không dùng `update_content` với `old_str` quá dài trên trang lớn.

#### A. Ghi đè toàn bộ trang (Fast & Safe - khuyên dùng khi render lại trang nháp):
```json
{
  "page_id": "3fe9e85c-c127-8054-b65c-f9ba67a6cfb3",
  "type": "replace_content",
  "replace_content": {
    "allow_deleting_content": true,
    "new_str": "# Tiêu Đề Mới\n\nNội dung..."
  }
}
```

#### B. Tìm & Thay thế có chủ đích (Chỉ dùng cho đoạn ngắn < 5 dòng):
```json
{
  "page_id": "3fe9e85c-c127-8054-b65c-f9ba67a6cfb3",
  "type": "update_content",
  "update_content": {
    "content_updates": [
      {
        "old_str": "### 📦 Cũ",
        "new_str": "Nội dung chèn thêm...\n\n### 📦 Cũ"
      }
    ]
  }
}
```

---

### 2. `API-post-page` (Tạo Trang Con Mới - Cực Nhanh & Không Sợ Vỡ Trang Cha)
Khi cần thêm một chuyên đề, một ghi chú lab hay một buổi họp, **luôn ưu tiên tạo trang con độc lập (Subpage)** thay vì nhồi vào trang cha:

```json
{
  "parent": {
    "page_id": "parent-page-id-here"
  },
  "properties": {
    "title": [
      {
        "text": {
          "content": "Chuyên Đề: Giải Thuật Dò Line AGV"
        }
      }
    ]
  },
  "children": [
    {
      "object": "block",
      "type": "heading_2",
      "heading_2": {
        "rich_text": [{ "type": "text", "text": { "content": "1. Tổng quan" } }]
      }
    },
    {
      "object": "block",
      "type": "paragraph",
      "paragraph": {
        "rich_text": [{ "type": "text", "text": { "content": "Khung sườn sẵn sàng để điền [ ]..." } }]
      }
    }
  ]
}
```

---

### 3. `API-patch-block-children` (Nối Thêm Khối Vào Cuối Trang)
Dùng khi trang đã có sẵn nội dung và chỉ muốn gắn thêm một Section mới mà không cần đọc lại toàn bộ trang:
```json
{
  "block_id": "target-page-id-or-block-id",
  "children": [
    {
      "object": "block",
      "type": "heading_1",
      "heading_1": {
        "rich_text": [{ "type": "text", "text": { "content": "Phụ Lục Mới" } }]
      }
    }
  ]
}
```

---

### 4. `API-post-search` (Tìm Kiếm Thông Minh Trước Khi Động Thủ)
Quy tắc bất di bất dịch từ `notion-cli`:
- **Luôn search trước:** Gọi `API-post-search` với từ khóa tên trang để lấy chính xác `id`.
- **Nếu có nhiều kết quả:** Liệt kê danh sách (Tên + ID) và hỏi người dùng, không bao giờ tự tiện sửa trang đầu tiên tìm thấy.

---

## 🎯 5 ACTION PLAYBOOKS (HỌC TỪ CURSOR-NOTION-PLUGIN)

### 📌 Playbook 1: Schema Introspection (Soi Database Trước Khi Thêm Dòng)
- **Bước 1:** Gọi `API-retrieve-a-database` với `database_id`.
- **Bước 2:** Đọc danh sách `properties` để biết chính xác:
  - Cột nào là `title` (Tên).
  - Cột nào là `select` (xem các option có sẵn: `Done`, `In Progress`, `Backlog`).
  - Cột nào là `date` hay `relation`.
- **Bước 3:** Tạo dòng mới đúng tên cột và kiểu dữ liệu.

### 📌 Playbook 2: Structured Document Templates (Định Hình Theo Loại Tài Liệu)
Tự động áp dụng khung sườn khi người dùng yêu cầu:

| Loại tài liệu | Cấu trúc chuẩn mực bắt buộc |
| :--- | :--- |
| **Meeting Notes** | Attendees `[ ]` ➔ Agenda ➔ Discussion Notes ➔ Action Items `[ ]` kèm Assignee |
| **Project / Đồ án** | Overview ➔ Functional Goals `[ ]` ➔ Timeline & Sơ đồ khối ➔ Task Tracker ➔ Risk Matrix |
| **Tech Spec / RFC** | Problem Statement ➔ Architecture Diagram ➔ Proposed Solution ➔ Alternatives Considered ➔ Trade-offs |
| **Lab Report** | Mục tiêu ➔ Thiết bị `[ ]` ➔ Sơ đồ đấu nối ➔ Bảng số liệu đo `[ ]` ➔ Nhận xét sai số |
| **Decision Doc** | Bối cảnh ➔ Quyết định chọn ➔ Lý do chọn ➔ Các phương án bị loại bỏ ➔ Tác động tương lai |

### 📌 Playbook 3: Developer & Task Pipeline (Quy Trình Chuyển Đổi Kỹ Thuật)
*Đúc kết từ `spec-to-implementation`, `tasks-plan`, và `tasks-explain-diff` của Notion.*

1. **Spec to Implementation:**  
   Bóc tách tài liệu yêu cầu (Spec) thành các Phase (Giai đoạn) ➔ Milestone ➔ Task con kèm tiêu chí nghiệm thu (Acceptance Criteria).
2. **Tasks Explain Diff:**  
   Khi có thay đổi mã nguồn lớn hoặc commit Git, tự động tạo trang giải trình kỹ thuật trên Notion:
   - Mục tiêu thay đổi (Why & What).
   - Bảng so sánh Trước/Sau (Before vs After).
   - Danh sách tệp bị ảnh hưởng kèm liên kết.
   - Hướng dẫn kiểm thử & Xác minh lỗi.
3. **Database Query Formatting:**  
   Khi truy vấn database Notion, kết xuất dưới dạng bảng Markdown tóm tắt (Tên, Trạng thái, Người phụ trách, Hạn chót), **tuyệt đối không dump JSON thô**.

### 📌 Playbook 4: Anti-Timeout Protocol (Quy Trình Chống Treo)
1. **Kiểm tra độ dài:** Nếu nội dung cập nhật > 1,000 từ, **KHÔNG** dùng `update_content`.
2. **Lựa chọn an toàn:**
   - Hoặc dùng `replace_content` để ghi một lần duy nhất.
   - Hoặc tạo một **Subpage con** (`API-post-page`) và chỉ chèn 1 link trỏ tới subpage đó ở trang cha.
3. **Chia nhỏ batch:** Nếu đẩy qua block children, mỗi mảng không quá 50 blocks.

---

### 📌 Playbook 4: Quy Trình Kiểm Soát Chất Lượng 3 Tầng & Tự Sửa Lỗi Tuyệt Đối (Zero-Defect Pipeline)

> [!CAUTION]
> **TÔN CHỈ TUYỆT ĐỐI:** AI không bao giờ bàn giao sản phẩm còn lỗi. Người dùng không phải là người đi tìm và chỉ ra từng lỗi vụn vặt!

```
┌────────────────────────────────────────────────────────────────────────┐
│ 1. PRE-FLIGHT AUDIT ➔ 2. LIVE RETRIEVAL ➔ 3. AUTO-CORRECTION LOOP      │
└────────────────────────────────────────────────────────────────────────┘
```

#### Bước 1: Tiền kiểm tĩnh trước khi gửi (Pre-flight Audit)
Trước khi gọi API đẩy nội dung lên Notion, chạy hàm quét chuỗi payload:
1. **KaTeX delimiters:**
   - Cấm markdown asterisks bên trong `$`: `r"\$[^$]*\*\*"`.
   - Cấm dấu ngoặc nhọn không cân bằng `{` vs `}` bên trong `$`.
   - Cấm ký tự xuống dòng `\n` bên trong `$`.
2. **Escape safety:**
   - Quét các chuỗi bị gãy do escape: `\neg` thành `\n` + `eg`, `\alpha` thành bell char `\x07`.
   - Bắt buộc dùng raw string `r"""..."""` hoặc thay thế bằng Unicode toán học chuẩn (`¬`, `∧`, `∨`, `⇒`, `⇔`, `⊨`, `≡`, `□`, `⊆`, `α`, `β`, `φ`).
3. **Table & Tag sanity:**
   - Kiểm tra các thẻ `<table>`, `<tr>`, `<td>`, `<callout>` đóng mở đầy đủ.
   - Đảm bảo mỗi dòng trong bảng tuân thủ đúng yêu cầu của đề bài (ví dụ: không để hàng khởi tạo làm 1 dòng lấy ra của thuật toán).
   - Ô bảng không chứa chuỗi văn bản unspaced quá dài gây nhảy dòng xấu.

#### Bước 2: Đẩy và mở ra đọc lại từ server Notion (Live Verification)
Ngay sau khi gọi `API-update-page-markdown` hoặc `API-post-page`:
- Bắt buộc gọi `API-retrieve-page-markdown` với `page_id`.
- Trích xuất toàn bộ văn bản thực tế mà Notion đã render.

#### Bước 3: Vòng lặp tự động sửa lỗi (Autonomous Self-Correction)
- Quét nội dung tải về tìm các mẫu lỗi:
  - `Phương trình không hợp lệ`
  - `invalid-equation`
  - `KaTeX`
  - `[Phương trình mới]`
  - `eg `, `lpha`, `Leftrightarrow`, `models` bị gãy.
- **Nếu phát hiện lỗi:** Tự động sửa lại mã nguồn payload ➔ Gọi lại `replace_content` ➔ Gọi lại `API-retrieve-page-markdown` kiểm tra lại.
- **Lặp lại cho đến khi sạch 100%** mới được in thông báo hoàn thành cho người dùng.

---

### 📌 Playbook 5: Math & KaTeX Escape Safety Protocol & Chuẩn Trình Bày Bảng

#### 1. Quy chuẩn biểu diễn toán học không lỗi:
- **Ưu tiên số 1: Sử dụng Unicode toán học trực tiếp:**
  - Logic mệnh đề & vị từ: `¬, ∧, ∨, ⇒, ⇔, ⊨, ≡, □, ⊆, ⊂, ∩, ∪, ∈, ∀, ∃, ⊕`
  - Ký tự Hy Lạp: `φ, α, β, ψ, θ, λ, μ`
  - Chỉ số trên & dưới: `₀, ₁, ₂, ₃, ₄, ₅, ₆, ₇, ₈, ₉, ⁿ, ², ³`
  - Lũy thừa: `2^(2ⁿ)`, `2^(2³) = 2⁸ = **256**`
  *(Unicode không phụ thuộc vào bộ render KaTeX của Notion, hiển thị hoàn hảo trên Web, Desktop, Mobile và Dark Mode).*
- **Nếu bắt buộc dùng KaTeX `$ ... $`:**
  - Escape kép: `\\neg`, `\\alpha`, `\\Leftarrow`, `\\models`.
  - Tuyệt đối không để `**` hay `_` bên trong `$`.
  - Tuyệt đối không để xuống dòng `\n` bên trong `$`.

#### 2. Quy chuẩn thiết kế bảng biểu dễ đọc (Table Anti-Clutter):
- **Tách dữ liệu khởi tạo:** Đưa các cấu hình dài, thông số khởi tạo, bộ đếm ban đầu ra một thẻ `<callout icon="⚙️" color="gray_bg">` phía trên bảng thay vì ép vào hàng đầu của bảng.
- **Định dạng cell ngắn gọn:** Dùng dấu chấm phẩy và khoảng trắng rõ ràng:
  - ❌ Kém: `R3: count(R3)=0, R4: count(R4)=1, R6: count(R6)=1` (bị ép dòng, vỡ chữ).
  - ✅ Chuẩn: `R3: 1 → 0 (đạt 0); R4: 2 → 1; R6: 2 → 1` (gọn gàng, dễ nhìn).

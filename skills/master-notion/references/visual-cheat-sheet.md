# 🎨 Master Notion – Visual & Diagramming Cheat Sheet

Tài liệu này cung cấp các đoạn mã mẫu trực quan (Mermaid, KaTeX, Callouts, Tables) được tối ưu hóa riêng cho bộ render của Notion.

---

## 1. Bộ Sưu Tập Mermaid Diagrams Cho Notion

Trong Notion, tạo một Code Block và chọn ngôn ngữ là `mermaid` (hoặc trong markdown dùng ` ```mermaid `). Notion sẽ tự động chuyển thành đồ thị tương tác.

### Mẫu 1: Gantt Chart Tiến Độ & Roadmap
Thích hợp cho: Lộ trình dự án, kế hoạch tháng/quý, phân chia sprint.

```mermaid
gantt
    title Kế Hoạch Triển Khai Quý 4 (Q4 Roadmap)
    dateFormat  YYYY-MM-DD
    axisFormat  %d/%m
    section Khởi Động
    Khảo sát & Nghiên cứu      :done,    des1, 2026-11-01, 2026-11-07
    Thống nhất Kiến trúc & Spec :active,  des2, 2026-11-08, 2026-11-14
    section Phát Triển
    Xây dựng Core API          :         dev1, 2026-11-15, 2026-12-05
    Phát triển Giao diện Web   :         dev2, 2026-11-20, 2026-12-10
    Tích hợp Hệ thống          :         dev3, 2026-12-06, 2026-12-15
    section Kiểm Thử & Ra Mắt
    Kiểm thử Tải & Bảo mật     :crit,    test1, 2026-12-16, 2026-12-22
    UAT & Nghiệm thu           :crit,    test2, 2026-12-23, 2026-12-28
    Chính thức Phát hành       :milestone, m1, 2026-12-29, 0d
```

---

### Mẫu 2: Flowchart Quy Trình / Luồng Quyết Định (Architecture & Process)
Thích hợp cho: Quy trình nghiệp vụ, kiến trúc hệ thống, sơ đồ ra quyết định.

```mermaid
graph TD
    User([Khách Hàng / User]) -->|Gửi Yêu Cầu| Gateway[API Gateway / Nginx]
    Gateway --> Auth{Xác thực Token?}
    
    Auth -- Thành công --> Service[Core Microservice]
    Auth -- Thất bại --> Reject[Trả lỗi 401 Unauthorized]
    
    Service --> Cache[(Redis Cache)]
    Service --> DB[(PostgreSQL Database)]
    Service --> Queue[RabbitMQ / Event Queue]
    
    Queue --> Worker[Worker Xử lý ngầm]
    Worker --> Notify[Thông báo Telegram / Email]
```

---

### Mẫu 3: Mindmap Phân Bổ Kiến Thức & Ý Tưởng
Thích hợp cho: Kế hoạch học tập, Brainstorming chiến lược, Cấu trúc sản phẩm.

```mermaid
mindmap
  root((🚀 Hệ Thống Sản Phẩm))
    Phân Hệ Người Dùng
      Đăng nhập đa phương thức
      Hồ sơ cá nhân & Bảo mật
      Bảng điều khiển tương tác
    Phân Hệ AI & Tự Động Hóa
      Phân tích dữ liệu thông minh
      Gợi ý cá nhân hóa
      Báo cáo tự động định kỳ
    Phân Hệ Thanh Toán
      Cổng thanh toán nội địa
      Thẻ quốc tế Stripe
      Quản lý thuê bao định kỳ
```

---

### Mẫu 4: Pie Chart Phân Bổ Tỷ Trọng / Ngân Sách
Thích hợp cho: Phân bổ ngân sách, tỷ trọng thời gian, cơ cấu nhân sự.

```mermaid
pie title Phân Bổ Ngân Sách Triển Khai (Tổng 100%)
    "Phát Triển & Lập Trình" : 45
    "Marketing & Tiếp Cận Khách Hàng" : 25
    "Hạ Tầng Cloud & Bảo Mật" : 15
    "Dự Phòng Rủi Ro" : 10
    "Pháp Lý & Vận Hành" : 5
```

---

### Mẫu 5: Sequence Diagram Luồng Tương Tác
Thích hợp cho: Mô tả giao tiếp kỹ thuật giữa các đối tượng / dịch vụ.

```mermaid
sequenceDiagram
    autonumber
    actor User as Người dùng
    participant App as Ứng dụng Web
    participant Server as Máy chủ Backend
    participant DB as Cơ sở dữ liệu

    User->>App: Nhấn "Tạo Kế Hoạch"
    App->>Server: POST /api/plans (payload)
    Server->>Server: Xác thực & Tính toán dữ liệu
    Server->>DB: Lưu bản ghi kế hoạch
    DB-->>Server: Trả về Record ID
    Server-->>App: HTTP 201 Created
    App-->>User: Hiển thị bảng điều khiển trực quan
```

---

## 2. Công Thức & Thẻ Chỉ Số KaTeX Nổi Bật

Trong Notion, bạn có thể tạo khối toán học bằng cách gõ `$$` rồi ấn Enter.

### Thẻ Thống Kê / KPI Bằng Callout (Khuyên Dùng Để Tránh Lỗi KaTeX Crash):
```markdown
<callout icon="📊" color="gray_bg">
**CHỈ SỐ TÀI CHÍNH MỤC TIÊU:**
- **Doanh thu mục tiêu:** 500.000.000 VNĐ
- **Chi phí dự tính:** 180.000.000 VNĐ
- **Lợi nhuận ròng (ROI):** +177,7%
</callout>
```

### Công Thức Đánh Giá / Tính Điểm (KaTeX Đơn Dòng An Toàn):
```latex
$$ \text{Priority Score (RICE)} = \frac{\text{Reach} \times \text{Impact} \times \text{Confidence}}{\text{Effort}} $$
```

---

## 3. Hệ Thống Callouts & Ký Hiệu Trực Quan Chuẩn Notion

| Biểu Tượng | Mục Đích | Màu Nền Đề Xuất trong Notion |
|---|---|---|
| 💡 | **Executive Summary / Điểm Sáng** | Xanh dương (Blue background) |
| 🎯 | **Mục Tiêu Trọng Tâm (Objectives)** | Xanh lá (Green background) |
| 🚀 | **Hành Động Khẩn (Action Items)** | Tím (Purple background) |
| ⚠️ | **Rủi Ro & Cảnh Báo (Risks)** | Vàng / Cam (Yellow/Orange background) |
| 🛑 | **Điểm Nghẽn Cần Gỡ (Blockers)** | Đỏ (Red background) |
| 📌 | **Lưu Ý & Nguyên Tắc Cốt Lõi** | Xám (Gray background) |

---

## 4. Danh Sách Cover Images Unsplash HD Tuyển Chọn

Dùng trực tiếp làm URL Cover cho Page:

- **Minimalist Office / Setup**:  
  `https://images.unsplash.com/photo-1497215728101-856f4ea42174?auto=format&fit=crop&w=1920&q=80`
- **Data & Analytics Dashboard**:  
  `https://images.unsplash.com/photo-1551288049-bebda4e38f71?auto=format&fit=crop&w=1920&q=80`
- **High-Tech / Future Code**:  
  `https://images.unsplash.com/photo-1526374965328-7f61d4dc18c5?auto=format&fit=crop&w=1920&q=80`
- **Modern Architecture / Strategic**:  
  `https://images.unsplash.com/photo-1486406146926-c627a92ad1ab?auto=format&fit=crop&w=1920&q=80`
- **Deep Study / Library Books**:  
  `https://images.unsplash.com/photo-1507842229450-7164ef1a0b33?auto=format&fit=crop&w=1920&q=80`
- **Nature Calm / Creative Flow**:  
  `https://images.unsplash.com/photo-1506744038136-46273834b3fb?auto=format&fit=crop&w=1920&q=80`

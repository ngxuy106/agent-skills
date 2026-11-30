# 🏛️ Bản Vẽ Kiến Trúc Modular Dashboard (Hub of Hubs)

Tài liệu đặc tả kiến trúc phân tầng chuẩn mực thế giới cho các hệ thống Notion OS (Life OS, Student OS, Project Command Center).

---

## 1. Triết Lý Thiết Kế "One-Screen Cockpit" (Trang Chủ Một Màn Hình)

- **Cấm Tuyệt Đối:** Không đặt các bảng cơ sở dữ liệu hàng trăm dòng hoặc văn bản dài dông dài trực tiếp trên trang chủ.
- **Tiêu Chuẩn Master:** Trang chủ là một **Cổng Điều Hướng (Navigation Portal)** cực kỳ thoáng đãng, chỉ hiển thị:
  1. *Header tối giản:* Ảnh Cover đen trắng / Kiến trúc + Icon đồng bộ.
  2. *Thanh điều hướng 5 Phân Hệ (Gallery Hubs).*
  3. *Tiêu điểm hôm nay (Today's Strict Focus):* Tối đa 3 việc P1/P2 trong ngày.
  4. *Focus Station:* Widget Pomodoro + Deep-link Notion Calendar.

---

## 2. Đặc Tả 5 Module Con (Sub-Hubs)

```
                       ┌─────────────────────────────┐
                       │ 🧭 EXECUTIVE HOME COCKPIT    │
                       └──────────────┬──────────────┘
         ┌────────────────────────────┼───────────────────────────┐
         │                            │                           │
┌────────▼────────┐          ┌────────▼────────┐         ┌────────▼────────┐
│ ⏰ TIME-BLOCKING │          │ 🎓 ACADEMIC HUB │         │ 🌿 LIFE OS      │
│ - Timeline 24h  │          │ - 8 Môn học     │         │ - Thói quen     │
│ - Board ngày    │          │ - Bài tập / Lab │         │ - Sức khỏe/Gym  │
│ - Chống đè lịch │          │ - Đồ án tốt ngh.│         │ - Tài chính     │
└─────────────────┘          └─────────────────┘         └─────────────────┘
                                      │
                         ┌────────────┴────────────┐
                         │                         │
                ┌────────▼────────┐       ┌────────▼────────┐
                │ 🚀 PROJECT LAB  │       │ 💡 BRAIN DUMP   │
                │ - FPGA STEP-MAX │       │ - Quick Capture │
                │ - ModelSim & Tcl│       │ - Triage Inbox  │
                │ - Sprint Review │       │ - Ghi chú nhanh │
                └─────────────────┘       └─────────────────┘
```

### Module 1: ⏰ Time-Blocking & Master Schedule Hub
- **Cơ sở dữ liệu:** `⏰ Lịch Trình Tác Vụ & Sự Kiện`
- **Thuộc tính:**
  - `Tên ca / Hoạt động` (Title)
  - `Thời gian (Kéo / Chọn)` (Date with Start & End Time)
  - `Thứ trong tuần` (Select: Thứ 2 ➔ Chủ Nhật)
  - `Lĩnh vực` (Select: Học tập, Lab, Tự học, Đời sống, Nghỉ ngơi)
  - `Trạng thái` (Status)
  - `Thời lượng` (Formula 2.0 tính giờ:phút)
  - `Cảnh báo trùng lịch` (Formula 2.0 phát hiện giao cắt thời gian)
- **Góc nhìn (Views):**
  - ⏱️ *Timeline View (Scale: Hours)*: Thước đo thời gian 24h, phát hiện đè giờ để kéo chỉnh.
  - 📋 *Kanban Board (Group by Thứ)*: Kéo thả các ca học giữa các ngày trong tuần.
  - 🗓️ *Calendar View*: Lịch tháng và kỳ thi.

### Module 2: 🎓 Academic & Knowledge HQ
- **Cơ sở dữ liệu:** `Môn Học & Khóa Học`
- **Quan hệ (Relation):** Liên kết 1-Nhiều với `Bài Tập & Dự Án Con`.
- **Nội dung bên trong:** Đề cương môn học, ghi chú bài giảng, tài liệu tham khảo, liên kết tới Google NotebookLM.

### Module 3: 🌿 Habits & Life OS
- **Cơ sở dữ liệu:** `Daily Habit Matrix`
- **Thuộc tính:** Uống nước (2L), Vận động thể thao (30p), Đọc sách (20 trang), Ngủ trước 23h30.
- **Tiện ích:** Thanh tiến độ đồ họa tuần tính toán tự động qua Formula 2.0.

### Module 4: 🚀 Project Sprint & Tech Work
- **Cơ sở dữ liệu:** `Sprint Deliverables`
- **Chuyên trách:** Đồ án kỹ thuật phức tạp (FPGA STEP-MAX10, STM32 Nhúng ARM, ModelSim).
- **Góc nhìn:** Gantt Roadmap (Mermaid), Backlog, Bảng phân công trách nhiệm RACI.

### Module 5: 💡 Brain Dump & Quick Capture Inbox
- **Chuyên trách:** Hộp thư tiếp nhận nhanh các ý tưởng, dặn dò của giảng viên, task phát sinh từ điện thoại.
- **Quy trình Triage (Xử lý hàng ngày):** Đọc ➔ Gán phân hệ (Học tập hay Đời sống) ➔ Chuyển vào Lịch trình hoặc Lưu trữ.

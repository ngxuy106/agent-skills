# 🌐 Hệ Sinh Thái Tích Hợp & Kết Nối Ngoại Vi Của Notion

Tài liệu hướng dẫn liên kết Notion với các ứng dụng bên ngoài: Lịch (Notion Calendar, Google Calendar, Apple Calendar), Tiện ích Widget nhúng, và Tự động hóa qua Webhooks / Make.com.

---

## 1. Tích Hợp Notion Calendar & Chống Xung Đột Lịch 2 Chiều

Notion Calendar (trước đây là Cron) là ứng dụng quản lý thời gian chính thức kết nối trực tiếp với Database Notion.

### A. Khả năng kết nối:
1. **Google Calendar:** Đồng bộ 2 chiều hoàn toàn (sự kiện Google Calendar hiện trên Notion và ngược lại).
2. **Apple Calendar (iCloud):** Kết nối qua Apple ID và *App-Specific Password* để đồng bộ dữ liệu.
3. **Apple Calendar App gốc (iOS/macOS):** Notion hỗ trợ đăng ký nhận lịch 1 chiều (Read-Only iCal Feed URL).

### B. Ưu điểm vượt trội:
- **Tự động nhận diện đè giờ:** Khi một lịch hẹn cá nhân (Google Meet/Bác sĩ) trùng với một ca học Notion, Notion Calendar sẽ báo động đỏ và xếp 2 khối song song.
- **Kéo thả 2 chiều:** Kéo dãn thanh thời gian trên Notion Calendar sẽ tự động cập nhật trường `Thời gian` trong Notion Database tương ứng.

### C. Cách tích hợp an toàn vào Dashboard Notion:
Vì Notion chặn nhúng iframe của Notion Calendar do chính sách bảo mật HTTP, giải pháp chuẩn là gắn khối Callout Deep-Link:

```markdown
<callout icon="🗓️" color="blue_bg">
**ĐIỀU HÀNH LỊCH TOÀN CẢNH (NOTION CALENDAR):**  
[Mở Bảng Lịch Trình Trên Trình Duyệt ↗](https://calendar.notion.so) | [Khởi Chạy Ứng Dụng Desktop ↗](notioncalendar://)
</callout>
```

---

## 2. Tiện Ích Widget Nhúng Trực Quan (Embed Widgets)

Dán trực tiếp các đường link sau vào khối `/embed` trong Notion:

| Loại Widget | Nhà Cung Cấp | Đường Dẫn Nhúng (Embed URL) | Mục Đích |
|---|---|---|---|
| **Minimalist Pomodoro** | Flocus | `https://flocus.com/minimalist-pomodoro-timer/` | Bộ đếm thời gian tập trung 25/5 chuẩn Dark mode |
| **Pomofocus** | Pomofocus | `https://pomofocus.io/` | Bộ đếm Pomodoro kinh điển có âm báo |
| **Retro Flip Clock** | Indify / WidgetBox | `https://indify.co/` | Đồng hồ số lật phong cách Vintage Aesthetic |
| **Lofi Deep Focus Music** | Spotify Embed | `https://open.spotify.com/embed/playlist/37i9dQZF1DX8Uebhn9wzrS` | Nhạc nền tập trung không lời |
| **Deep Focus Beats** | Spotify Embed | `https://open.spotify.com/embed/playlist/37i9dQZF1DWZeKCadgRdKQ` | Sóng não alpha và ambient sound |

---

## 3. Tự Động Hóa Với Native Buttons & Webhooks

### A. Khối Nút Bấm Nội Tại (Native Notion Buttons):
- **Nút "Bắt đầu ca học mới":** Tự động tạo 1 trang mới trong Database Lịch trình, gán `Thời gian` = `Now()`, `Trạng thái` = `In Progress`.
- **Nút "Hoàn thành ngày hôm nay":** Chuyển tất cả task `In Progress` thành `Done`.

### B. Tự Động Hóa Qua Webhooks / Make.com:
- **Telegram Quick Dump:** Tạo bot Telegram, mỗi khi người dùng gửi tin nhắn hoặc ghi âm ➔ Webhook Make.com bóc tách và đẩy thẳng vào module `Brain Dump Inbox` trong Notion.
- **LMS Canvas / Moodle:** Đồng bộ bài tập giảng viên giao trên web trường về thẳng `Academic Hub`.
- **GitHub Pull Requests:** Tự động đánh dấu hoàn thành task khi PR được merge vào nhánh chính.

# IoT Extensions — Mở rộng UI cho ESP32 / Hệ thống Nhúng

> **Điều kiện kích hoạt:** CHỈ đọc và áp dụng tài liệu này khi dự án mở rộng sang **Web Server nhúng trực tiếp trên MCU**, **biểu đồ telemetry thời gian thực**, hoặc **điều khiển phần cứng trực tiếp** (DAC/PWM/Relay/OTA). Không áp dụng thừa cho web điều khiển cục bộ đơn giản trên PC.

---

## 1. Giao diện Offline-First cho Web Server trên MCU (LittleFS / SPIFFS / PROGMEM)

Khi trang web được phục vụ trực tiếp từ ESP32 (đặc biệt qua Wi-Fi SoftAP không có Internet):
- **Không phụ thuộc CDN ngoài:** Không tải Google Fonts, icon từ CDN hay thư viện JS/CSS từ Internet. Dùng font hệ thống (`system-ui`, `ui-monospace`) và SVG nội tuyến gọn nhẹ.
- **Tối ưu dung lượng Flash & RAM:**
  - Ưu tiên HTML/CSS/JS thuần hoặc bundle tối giản; mục tiêu sau nén `gzip` dưới **50–100 KB**.
  - Tránh nhúng ảnh bitmap nặng; dùng CSS và SVG tối giản.
- **Giảm số lượng request đồng thời:** ESP32 HTTP server có giới hạn socket đồng thời; gộp CSS/JS hoặc nhúng inline vào 1 file `index.html.gz` khi phù hợp để tránh nghẽn kết nối.
- **Responsive cho di động:** Người dùng thường mở trang cấu hình Wi-Fi/ESP32 bằng điện thoại khi nối vào AP của mạch — thiết kế cột đơn gọn gàng trên màn hình 360–430px.

---

## 2. Telemetry & Biểu đồ thời gian thực (WebSocket / SSE / BLE Notify)

Khi hiển thị tín hiệu ADC/DAC, cảm biến, dòng điện, nhiệt độ liên tục:
- **Ring Buffer cố định kích thước:** Giới hạn số mẫu lưu trong RAM trình duyệt (ví dụ 200–1000 điểm) để tránh rò rỉ bộ nhớ khi mở tab nhiều giờ.
- **Vẽ bằng `<canvas>` thay vì cập nhật DOM liên tục:**
  - Tách luồng nhận dữ liệu (ghi vào buffer) khỏi luồng vẽ (`requestAnimationFrame` giới hạn 15–30 FPS).
  - Hỗ trợ scale theo `window.devicePixelRatio` để nét vẽ sắc trên màn hình HiDPI.
- **Tiện ích phân tích tối thiểu:**
  - Nút **Tạm dừng / Tiếp tục** (`Pause/Resume`) để soi điểm dữ liệu mà không làm gián đoạn kết nối.
  - Hiển thị giá trị tức thời + `Min / Max / Avg` với `tabular-nums`.
  - Tùy chọn **Xuất CSV/JSON** nếu người dùng cần lưu số liệu đo.

---

## 3. Điều khiển phần cứng an toàn (Hardware-Safe UI)

Khi giao diện tác động trực tiếp đến phần cứng thật (điện áp DAC, xung PWM, động cơ, relay, nạp firmware OTA):
- **Debounce / Throttle điều khiển liên tục:** Với thanh trượt (slider) DAC/PWM, dùng *throttle* (ví dụ 50–100ms/gói) khi kéo và gửi chắc chắn giá trị cuối cùng khi thả tay — tránh spam tràn buffer UART/BLE/Wi-Fi của MCU.
- **Phản hồi hai chiều (Echo/Ack):** Phân biệt rõ giá trị *người dùng vừa đặt (Target)* và giá trị *mạch xác nhận đang chạy (Actual)*; không tự giả định mạch đã đổi trạng thái nếu chưa có phản hồi.
- **Luồng nạp Firmware / OTA an toàn:**
  - Chia pha rõ ràng: *Chuẩn bị/Build → Kết nối → Truyền dữ liệu (% + tốc độ KB/s) → Xác thực checksum → Khởi động lại*.
  - Bắt buộc có hộp thoại xác nhận trước khi flash; khóa mọi điều khiển khác trong lúc đang nạp; hiển thị hướng dẫn khôi phục nếu rớt kết nối giữa chừng.
- **Heartbeat & Watchdog trên UI:** Theo dõi thời gian gói tin gần nhất (`lastSeen`). Nếu quá ngưỡng timeout (ví dụ 3–5 giây) mà không nhận phản hồi, tự chuyển trạng thái sang **Mất tín hiệu / Stale**, khóa nút điều khiển nhạy cảm và cảnh báo rõ cho người dùng.
- **Nút dừng khẩn cấp / Reset (nếu có tải công suất/cơ cấu chấp hành):** Đặt tách biệt về mặt thị giác và vị trí, không cần nhiều bước lồng nhau khi cần ngắt an toàn.

---
name: uidesign
description: >-
  Thiết kế, nâng cấp, tinh gọn và kiểm định giao diện web/dashboard (đặc biệt
  hợp cho bảng điều khiển cục bộ, công cụ kỹ thuật và hệ thống ESP32/IoT). Kết
  hợp tư duy thẩm mỹ có chủ đích (frontend-design) và quy trình làm cứng/tối ưu
  trải nghiệm (impeccable), kèm nhánh mở rộng IoT theo nhu cầu. Kích hoạt khi
  gọi /uidesign hoặc khi người dùng yêu cầu thiết kế, làm đẹp, tối ưu, audit UI/UX.
---

# UI Design — Thiết kế & Tối ưu Giao diện (`/uidesign`)

Skill hợp nhất giúp AI thiết kế và nâng cấp giao diện web **có chủ đích, gọn gàng, chắc chắn trạng thái**, tránh hoàn toàn kiểu "dashboard AI mặc định". Mặc định tối ưu tốt cho **web điều khiển cục bộ (PC/localhost) và ứng dụng kỹ thuật**, đồng thời có nhánh mở rộng sẵn cho **IoT/ESP32** khi dự án phát triển thêm.

> **Nguồn kế thừa & Ghi nhận:** Tổng hợp và tinh lọc từ `anthropics/skills/frontend-design` (commit `6e83444ffacecd38b93d1be8381967de84a427f6`) và `pbakaus/impeccable` (Apache 2.0, commit `63469aab280ac4e0829ef97f85f7a224c85569ca`), bổ sung chuẩn thực chiến cho giao diện điều khiển phần cứng và IoT.

---

## 1. Chọn chế độ làm việc (Mode)

Xác định chế độ phù hợp nhất với yêu cầu hiện tại trước khi sửa code:

| Chế độ | Khi nào dùng | Trọng tâm |
| :--- | :--- | :--- |
| **Operate / Tool** *(mặc định cho bảng điều khiển phần cứng)* | Dashboard cục bộ, công cụ điều khiển thiết bị, console log, cấu hình | Chính xác, phản hồi trạng thái rõ ràng, mật độ thông tin hợp lý, thao tác an toàn, không màu mè thừa |
| **Design / Redesign** | Tạo trang mới hoặc làm mới toàn bộ diện mạo | Định hình bản sắc thị giác, bảng màu, typography và bố cục riêng theo đúng ngữ cảnh sản phẩm |
| **Distill & Polish** | Giao diện đã có nhưng rối, rườm rà hoặc thiếu sắc nét | Cắt bỏ yếu tố thừa, làm rõ phân cấp thị giác, chuốt khoảng cách và chuyển động phản hồi |
| **Harden & Audit** | Cần làm chắc chắn trước khi dùng thật hoặc rà soát lỗi UI/UX | Xử lý đủ trạng thái rỗng/đang tải/lỗi/mất kết nối, chống bấm đúp, kiểm tra độ tương phản và responsive |

---

## 2. Quy trình 4 bước (Progressive Disclosure)

### Bước 1: Đọc ngữ cảnh thực tế
- Đọc mã nguồn giao diện hiện có (HTML/CSS/JS/Framework, design tokens, luồng API/WebSocket/BLE nếu có).
- Xác định rõ: **ai dùng**, **dùng ở màn hình nào**, **hành động chính là gì**, và **rủi ro thao tác nhầm là gì** (ví dụ: nạp firmware, ghi cấu hình, ngắt kết nối).
- Nếu người dùng chỉ muốn góp ý/đề xuất trước, trình bày phương án thay đổi cụ thể trước khi sửa file.

### Bước 2: Nạp bộ quy chuẩn thiết kế lõi
- **Bắt buộc đọc [`references/design-craft.md`](references/design-craft.md)** trước khi tạo mới hoặc chỉnh sửa UI.
- Chốt ngắn gọn 4 quyết định trước khi code:
  1. **Hướng thẩm mỹ & Bảng màu:** Nền, bề mặt (surface), chữ chính/phụ, 1 màu nhấn (accent) và bộ màu trạng thái ngữ nghĩa (`OK / Busy / Warn / Error`).
  2. **Typography & Số liệu:** 1–2 họ chữ rõ ràng, dùng `font-variant-numeric: tabular-nums` cho mọi chỉ số kỹ thuật, timestamp, phần trăm, RSSI/RTT.
  3. **Phân cấp & Bố cục:** Việc quan trọng nhất nổi bật ngay tầm mắt; không lồng thẻ trong thẻ (card-in-card) một cách vô nghĩa.
  4. **Máy trạng thái (State Machine):** Liệt kê đủ trạng thái của từng nút/khối (*Idle → Pending → Active/Success → Error/Disconnected*).

### Bước 3: Mở rộng IoT (CHỈ nạp khi dự án có nhu cầu)
**Không đọc và không áp dụng** phần mở rộng IoT nếu dự án chỉ là web điều khiển cục bộ đơn giản trên máy tính.

Chỉ đọc [`references/iot-extensions.md`](references/iot-extensions.md) khi dự án thực sự có một trong các yêu cầu sau:
- Nhúng giao diện trực tiếp vào Web Server trên MCU (ESP32 LittleFS / SPIFFS / PROGMEM) cần chạy **Offline-First** (không CDN, gói gọn dung lượng).
- Vẽ **biểu đồ telemetry thời gian thực** (ADC, DAC, cảm biến, sóng, log tần suất cao) qua WebSocket / SSE / BLE Notify.
- Điều khiển phần cứng trực tiếp cần **Hardware-Safe UI** (thanh trượt PWM/DAC cần debounce/throttle, nút dừng khẩn cấp, OTA từng pha, heartbeat/watchdog).

### Bước 4: Thực thi gọn & Kiểm chứng (Validation)
- Giữ thay đổi gọn, tôn trọng cấu trúc mã nguồn và công cụ có sẵn của dự án (không tự ý kéo thêm framework nặng khi HTML/CSS/JS thuần đã giải quyết tốt).
- **Kiểm chứng bắt buộc trước khi báo xong:**
  1. Kiểm tra hiển thị thực tế trên trình duyệt (hoặc đọc lại kỹ toàn bộ layout/CSS nếu không có trình duyệt) ở cả màn hình desktop và khung hẹp.
  2. Kiểm tra đủ các trạng thái biên: chưa kết nối, đang xử lý (loading/progress), lỗi, log trống, văn bản dài.
  3. Kiểm tra không phát sinh lỗi console/JS, độ tương phản chữ dễ đọc, focus bàn phím rõ ràng, nút nguy hiểm có bước bảo vệ phù hợp.
  4. Báo cáo ngắn gọn: đã thay đổi gì, mức xác minh đạt được, và điểm nào còn cần người dùng tự thử trên thiết bị thật.

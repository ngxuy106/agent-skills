# Design Craft — Quy chuẩn Thẩm mỹ, Tinh gọn & Làm cứng UI

Tài liệu tham chiếu lõi cho skill `uidesign` (kế thừa từ `frontend-design` và `impeccable`). Đọc trước khi tạo mới hoặc chỉnh sửa giao diện.

---

## 1. Định hướng thẩm mỹ & Tránh "AI Slop"

Thiết kế phải bám sát **bản chất sản phẩm**. Một bảng điều khiển mạch ESP32/kỹ thuật cần mang cảm giác của **thiết bị đo/bảng điều khiển chính xác** (rõ ràng, sắc nét, có trật tự), không giống landing page quảng cáo hay template SaaS đại trà.

**Các dấu hiệu "AI tạo tự động" cần tránh:**
- Nền tím/gradient cầu vồng vô nghĩa hoặc phát sáng neon quá đà làm giảm độ tương phản.
- Lồng nhiều lớp thẻ trong thẻ (*card-in-card*), mọi khối đều bo góc to + đổ bóng dày giống hệt nhau.
- Đánh số giả `01 / 02 / 03` cho các khối không có thứ tự tuần tự thực sự.
- Nhấn mạnh 1 từ đơn lẻ trong tiêu đề bằng màu khác hoặc in nghiêng một cách gượng ép.
- Dùng chữ IN HOA (`ALL CAPS`) dày đặc cho mọi nhãn nhỏ.
- Hiệu ứng *fade-and-slide-up* lặp lại trên mọi khung hoặc *hover-lift* nảy lên ở mọi thẻ dù thẻ đó không bấm được.
- Khối thống kê kiểu "con số khổng lồ + nhãn nhỏ + viền gradient" khi dữ liệu thực tế chỉ là trạng thái đơn giản.

---

## 2. Typography & Đọc số liệu kỹ thuật

- **Số họ chữ:** Dùng 1 họ chữ (hoặc tối đa 2 họ có độ tương phản rõ: sans-serif cho UI + monospace cho log/mã/địa chỉ).
- **Số liệu căn thẳng cột:** Bắt buộc áp dụng `font-variant-numeric: tabular-nums` cho timestamp, phần trăm tiến độ, RSSI, latency (`ms`), tần số, điện áp, địa chỉ hex.
- **Độ dài dòng:** Văn bản mô tả không vượt quá ~75–80 ký tự/dòng để mắt dễ quét.
- **Phân cấp rõ ràng:** Khác biệt giữa tiêu đề trang, tiêu đề khối, nhãn phụ và giá trị chính phải nhận ra ngay bằng cỡ chữ, độ đậm và màu sắc (không cần thêm nhãn thừa kiểu "SECTION:").

---

## 3. Màu sắc & Cấu trúc thị giác

- **Bảng màu tiết chế:** 1 màu nền chính, 1–2 sắc độ bề mặt (surface) phân tầng nhẹ, chữ có độ tương phản cao, và **1 màu nhấn (accent)** cho hành động chính.
- **Màu trạng thái ngữ nghĩa (Semantic Status):**
  - `Neutral / Muted`: Chưa kết nối, chưa kích hoạt, nhàn rỗi.
  - `Info / Accent`: Đang quét, đang kết nối, đang build/truyền dữ liệu.
  - `Success`: Đã kết nối, phản hồi `PING` đạt, nạp hoàn tất.
  - `Warning`: Tín hiệu yếu, đang kết nối lại, cần chú ý trước khi thao tác.
  - `Danger / Error`: Lỗi kết nối, thất bại, hành động phá hủy/cần xác nhận.
- **Đường viền & Phân cách là thông tin:** Dùng đường kẻ mảnh, khoảng trống (whitespace) và căn lề nhất quán để nhóm chức năng thay vì trang trí.

---

## 4. Chuyển động & Phản hồi tương tác (Motion)

- Chỉ dùng chuyển động khi nó **trả lời hành động của người dùng** hoặc **báo trạng thái đang chạy** (mở/đóng ngăn, xác nhận bấm nút, thanh tiến trình, spinner khi chờ phản hồi).
- Thời lượng ngắn và dứt khoát (`120–220ms`), ưu tiên `opacity` và `transform`, tôn trọng `@media (prefers-reduced-motion: reduce)`.
- Không gắn hiệu ứng chuyển động trang trí gây xao nhãng trên bảng điều khiển kỹ thuật.

---

## 5. Làm cứng giao diện (Harden) & UX Copy

### A. Máy trạng thái đầy đủ
Mọi hành động bất đồng bộ (kết nối BLE/Wi-Fi, gửi `PING`, build, nạp firmware) phải thể hiện rõ:
1. **Idle:** Nút rõ ràng, trạng thái hiện tại trung thực.
2. **Pending / Busy:** Khóa nút chống bấm đúp, đổi nhãn hành động (`Đang kết nối...`, `Đang build...`), hiển thị tiến độ nếu có.
3. **Success:** Cập nhật trạng thái mới, mở khóa các nút phụ thuộc (ví dụ: mở `Gửi PING` sau khi kết nối BLE thành công), ghi 1 dòng log rõ ràng.
4. **Error / Timeout:** Mở lại nút để thử lại, nêu rõ *chuyện gì vừa xảy ra* và *bước xử lý tiếp theo*.

### B. Ngôn ngữ giao diện (UX Copy)
- Dùng động từ trực tiếp, viết hoa chữ cái đầu câu (*Sentence case*), không dài dòng.
- **Thông báo lỗi không xin lỗi chung chung:** Thay vì *"Rất tiếc, đã có lỗi xảy ra"*, viết *"Không tìm thấy thiết bị ESP32-S3-DAC qua BLE. Kiểm tra nguồn mạch và bật Bluetooth trên máy tính."*
- **Trạng thái trống (Empty state):** Ngắn gọn và gợi ý hành động (ví dụ trong nhật ký thao tác).

---

## 6. Checklist kiểm định nhanh (Audit)

Trước khi hoàn thành, rà soát đủ 6 mục:
- [ ] **Tương phản:** Chữ thường đạt tỷ lệ tương phản tối thiểu `4.5:1`; chữ lớn/icon trạng thái tối thiểu `3:1`.
- [ ] **Vùng bấm:** Nút bấm và điều khiển chính cao tối thiểu `36–44px`, có khoảng cách đủ để không bấm nhầm nút kế bên.
- [ ] **Focus & Bàn phím:** Nút và ô nhập có `:focus-visible` rõ ràng.
- [ ] **Không giật layout (CLS):** Khi trạng thái đổi (ví dụ `Chưa kết nối` → `Đang kết nối...` → `Đã kết nối`), không làm nhảy dòng hay xô lệch các nút bên cạnh.
- [ ] **Responsive:** Hiển thị gọn gàng trên cả cửa sổ rộng và cửa sổ chia đôi màn hình (~480–768px).
- [ ] **An toàn thao tác:** Các nút có tác động lớn (như nạp firmware, xóa cấu hình, reset mạch) phân tách thị giác rõ với nút kiểm tra thông thường và có bước xác nhận khi cần.

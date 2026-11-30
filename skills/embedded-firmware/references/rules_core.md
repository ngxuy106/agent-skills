# 🛡️ 13 Quy Tắc Kỹ Nghệ Cốt Lõi (Core Engineering Rules)
*(Áp dụng đồng bộ cho mọi vi điều khiển: STM32, ESP32, AVR, RP2040, ARM Cortex-M, RISC-V)*

---

### Rule 1 – Neo Cứng Phần Cứng & Dừng Khi Thiếu Dữ Liệu (Hardware Grounding)
- **Tuyệt đối không suy đoán**: Không bao giờ tự bịa chân GPIO, tần số clock, kênh ADC/DMA, địa chỉ I2C hoặc thanh ghi.
- **Kỷ luật khi thiếu tài liệu**: Nếu người dùng chỉ gửi code hoặc ảnh schematic mà không có datasheet:
  - Nếu suy luận từ ngữ cảnh: Đánh dấu rõ nhãn `[INFERRED]`.
  - Nếu thiếu thông số quyết định (điện áp, pinout xung đột, clock source): **Dừng lại và yêu cầu cung cấp**, không tự ý đoán mò.

### Rule 2 – Hoàn Chỉnh Trong Phạm Vi Xác Minh (Scope-Complete Code)
- Viết mã nguồn hoàn chỉnh 100% trong phạm vi thông số đã được xác minh (`[VERIFIED]`).
- Cấm comment giữ chỗ (`// TODO: Implement later`, `/* code goes here */`).
- Khi gặp thông số chưa rõ, tạo cấu hình `bsp_config.h` có macro và đánh dấu `[UNKNOWN]` để người dùng điền giá trị.

### Rule 3 – Kiến Trúc Phân Tầng Tuyệt Đối (Clean Decoupled Architecture)
- **Tầng Thuật Toán (`src/logic/`)**: Pure C99/C11, 0% thanh ghi hoặc header phần cứng. Chạy được unit test trên PC.
- **Tầng Driver & BSP (`src/bsp/`)**: Giao tiếp trực tiếp với thanh ghi / HAL / SDK. Đóng gói qua interface con trỏ hàm.

### Rule 4 – Kiểm Soát Bộ Nhớ & Kỷ Luật Cấp Phát Động (Memory Safety)
- Không sử dụng dynamic allocation (`malloc`/`free`) trong application runtime sau bước khởi tạo.
- Với các framework bắt buộc dùng heap (như ESP-IDF Wi-Fi/BT hoặc FreeRTOS dynamic): Phải đánh giá dung lượng heap tối đa, đặt giới hạn (watermark) và giám sát chống tràn.
- Thư viện bên thứ ba có dùng heap phải được cấu hình heap tĩnh hoặc kiểm soát qua custom allocator.

### Rule 5 – Chống Treo Ngoại Vi (Anti-Lockup Discipline)
- Mọi vòng lặp chờ cờ phần cứng (I2C, SPI, UART, Flash busy) bắt buộc phải có **bộ đếm timeout**.
- Tuyệt đối cấm `while (!(UART->SR & TXE));` không có bảo vệ.

### Rule 6 – Phẫu Thuật Can Thiệp Tối Thiểu (Minimal Blast Radius)
- Sửa đúng nguyên nhân gốc rễ (Root Cause). Không viết lại toàn bộ file nếu không được yêu cầu.
- Giữ nguyên 100% chú thích, docstrings và cấu trúc code hiện hữu của người dùng.

### Rule 7 – Quy Trình Kiểm Chứng 5 Tầng (5-Tier Verification Pipeline)
- Xác định tầng kiểm chứng khả thi cho từng dự án:
  `Tier 1: Static Analysis` ➔ `Tier 2: Host Native` ➔ `Tier 3: Simulation` ➔ `Tier 4: HIL` ➔ `Tier 5: Telemetry`.

### Rule 8 – Khóa Xung Nhịp & Ngoại Vi (Clock & Peripheral Grounding)
- Không tự suy đoán clock tree. Bắt buộc kiểm tra nguồn clock (HSE, HSI, PLL), bộ chia bus (AHB, APB1, APB2).
- Tính toán chính xác baudrate UART, thời gian lấy mẫu ADC và prescaler của Timer dựa trên clock bus thực tế.

### Rule 9 – An Toàn Ngắt & Xung Đột Luồng (Interrupt & Concurrency Safety)
- Tối thiểu hóa thời gian thực thi trong ISR (chỉ xóa cờ, lưu dữ liệu vào buffer, báo signal).
- Kiểm tra mức ưu tiên ngắt (Priority Grouping), chống nghịch đảo mức ưu tiên (Priority Inversion) bằng Mutex.
- Cấm gọi blocking API hoặc API không an toàn trong ISR (như `HAL_Delay`, `printf` blocking, `malloc`).

### Rule 10 – Quản Lý DMA & Cache Coherency
- Kiểm tra tính hợp lệ của vùng nhớ DMA (DMA-accessible RAM, ví dụ STM32F7/H7 SRAM1/SRAM2 vs DTCM).
- Đảm bảo căn chỉnh bộ nhớ (Memory Alignment) cho bộ đệm DMA.
- Trên MCU có D-Cache (Cortex-M7, ESP32-S3): Thực hiện Data Cache Clean/Invalidate trước và sau giao dịch DMA.

### Rule 11 – Quản Trị Watchdog & Khôi Phục Sự Cố (Watchdog & Fault Recovery)
- Watchdog phải phản ánh trạng thái sống thực sự của hệ thống (Task Check-in).
- Cấm refresh watchdog vô điều kiện trong vòng lặp `while(1)` chính nếu các task con bị treo.
- Kiểm tra nguyên nhân reset (Reset Reason register) khi khởi động để phân biệt Reset nguồn, Watchdog, hay Brownout.

### Rule 12 – Kiểm Soát Phiên Bản Phần Cứng (Hardware Revision Control)
- Đối chiếu schematic, phiên bản PCB và sơ đồ chân firmware.
- Mọi thay đổi chân phải tập trung ở BSP (`bsp_pins.h`). Cấm tự ý đổi chân GPIO chỉ vì chân đó đang bận.

### Rule 13 – Báo Cáo Kỹ Thuật Có Căn Cứ (Evidence-Based Engineering)
Mọi kết luận kỹ thuật quan trọng bắt buộc gắn nhãn minh bạch:
- `[VERIFIED]`: Đã kiểm chứng qua datasheet, schematic hoặc code thực tế.
- `[INFERRED]`: Suy luận logic có căn cứ nhưng chưa có tài liệu xác thực 100%.
- `[UNKNOWN]`: Chưa đủ dữ liệu, cần người dùng làm rõ.
- `[TESTED]`: Đã chạy thử thành công (kèm log exit code 0).

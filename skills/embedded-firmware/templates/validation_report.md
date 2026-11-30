# 📋 Báo Cáo Khám Nghiệm Phần Cứng & Xác Minh Firmware (Hardware Validation Report)

**Dự án:** [Điền tên dự án]  
**Phiên bản Phần cứng (PCB Rev):** [Điền Rev A / B / 1.0]  
**Thời gian tạo:** [YYYY-MM-DD]  
**Kỹ sư thực hiện:** Antigravity Embedded Intelligence Engine  

---

## 1. Tóm Tắt Khám Nghiệm Tổng Thể (Executive Summary)

| Hạng Mục | Thông Số Xác Minh | Trạng Thái Bằng Chứng | Nguồn Tài Liệu |
| :--- | :--- | :--- | :--- |
| **Vi điều khiển (MCU)** | [Tên MCU, ví dụ: ESP32-S3-WROOM-1 / STM32F401CCU6] | `[VERIFIED]` | Schematic `U1` & Datasheet Trang [...] |
| **Gói chân (Package)** | [QFN48 / LQFP64 / UFQFPN48] | `[VERIFIED]` | File PCB `.kicad_pcb` |
| **Nguồn xung nhịp chính** | [HSE 25MHz / HSI 16MHz] | `[VERIFIED]` | Schematic `Y1` & Cấu hình PLL |
| **Điện áp hoạt động** | [3.3V từ LDO U2 / 5V VBUS] | `[VERIFIED]` | Power Tree Analysis |
| **Linh kiện DNP** | [Danh sách linh kiện không hàn, ví dụ R12, C8] | `[VERIFIED]` | BOM & Ảnh chụp bo mạch |

---

## 2. Bảng Đối Chiếu Sơ Đồ Chân (Pinout Cross-Validation Matrix)

| Chân MCU | Tên Net (Schematic) | Chức Năng Ngoại Vi | Mức Tích Cực / Trở Kéo | Trạng Thái Bằng Chứng | Trích Dẫn Trang Datasheet |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `GPIO17` | `UART_TX` | USART1 TX | Trở kéo ngoài 10k | `[VERIFIED]` | Datasheet Trang 24, Bảng 3 |
| `GPIO18` | `UART_RX` | USART1 RX | Mặc định | `[VERIFIED]` | Datasheet Trang 24, Bảng 3 |
| `PC13`   | `LED_STATUS` | GPIO Output | Active LOW | `[VERIFIED]` | Schematic Sheet 1 |
| `PB6`    | `I2C1_SCL` | I2C1 Clock | Trở kéo ngoài 4.7k | `[VERIFIED]` | Schematic Sheet 2 |
| `PB7`    | `I2C1_SDA` | I2C1 Data | Trở kéo ngoài 4.7k | `[VERIFIED]` | Schematic Sheet 2 |

---

## 3. Khám Nghiệm Cây Nguồn & Xung Nhịp (Power & Clock Tree Audit)

### Cây Nguồn (Power Tree)
- `VBUS (5.0V)` ➔ LDO `AMS1117-3.3` (U2) ➔ `+3V3 Rail` (Cấp cho MCU & Cảm biến).
- **Kiểm tra tụ lọc nguồn (Decoupling Capacitors)**:
  - `[VERIFIED]`: 3x 100nF đặt sát chân `VDD1`, `VDD2`, `VDD3` trên file PCB.

### Cây Xung Nhịp (Clock Tree)
- `[VERIFIED]` Tần số thạch anh ngoài: `25.000 MHz`.
- `[VERIFIED]` Tần số Bus: `HCLK = 84MHz`, `APB1 = 42MHz`, `APB2 = 84MHz`.
- `[VERIFIED]` Baudrate UART tính theo APB2 (84MHz): `BRR = 84000000 / 115200 = 729.16` (Sai số 0.02%).

---

## 4. Danh Sách Nghi Vấn Cần Người Dùng Xác Nhận (`[UNKNOWN]`)

- [ ] `[UNKNOWN]` Chân AD0 của cảm biến IMU `U3` nối về đâu? (Quyết định địa chỉ I2C 0x68 hay 0x69).
- [ ] `[UNKNOWN]` Jumper `J3` trên ảnh bo mạch có được hàn ngắn mạch hay không?

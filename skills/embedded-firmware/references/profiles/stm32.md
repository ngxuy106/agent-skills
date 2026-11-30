# 🔌 STM32 Profile – Kỹ Nghệ Firmware Dòng STM32 (ARM Cortex-M)

---

## 1. Bản Đồ Ngữ Cảnh Kỹ Thuật (Context & Frameworks)
- **Frameworks**: STM32Cube HAL (tiện dụng nhưng cồng kềnh), LL (Low-Layer, tối ưu hiệu năng), Bare-metal CMSIS, FreeRTOS.
- **Trọng tài xung nhịp (Clock Tree Grounding)**:
  - Khi cấu hình baudrate UART, timer prescaler, bắt buộc kiểm tra xem ngoại vi nằm trên bus nào:
    - **APB1 Bus** (thường giới hạn tần số thấp hơn, ví dụ 42MHz trên F401/F407): Chứa USART2, USART3, I2C1, I2C2, SPI2, TIM2..TIM5.
    - **APB2 Bus** (chạy full core hoặc tần số cao hơn, ví dụ 84MHz): Chứa USART1, USART6, SPI1, ADC1, TIM1.
  - Lưu ý nhân đôi tần số Timer trên APB bus khi APB prescaler != 1.

---

## 2. Kỷ Luật DMA & Bộ Nhớ (DMA Streams & Alignment)
- **Phân luồng DMA**: DMA1 chỉ kết nối ngoại vi bus APB1/bộ nhớ; DMA2 kết nối ngoại vi APB2 và hỗ trợ Memory-to-Memory.
- **D-Cache Coherency (Cortex-M7: STM32F7 / H7)**:
  - Bộ đệm DMA đặt tại SRAM không có cache hoặc phải gọi hàm dọn cache:
    - Trước khi gửi DMA (TX): `SCB_CleanDCache_by_Addr(addr, len);`
    - Sau khi nhận DMA (RX): `SCB_InvalidateDCache_by_Addr(addr, len);`
- **Bộ đệm tròn DMA**: Sử dụng cờ Half-Transfer (`HT`) và Transfer-Complete (`TC`) để xử lý luồng âm thanh/dữ liệu liên tục không gián đoạn.

---

## 3. Quy Tắc Đối Chiếu Tệp `.ioc` (CubeMX Parser Discipline)
- Khi dự án có tệp `.ioc`: AI phải đọc trực tiếp tệp `.ioc` để trích xuất chân phần cứng, không đoán:
  - `PinOutPanel.Pin.PC13 = GPIO_Output` ➔ Khóa chân LED tại PC13.
  - `RCC.HSE_VALUE = 25000000` ➔ Thạch anh ngoài 25MHz.
  - `NVIC.PriorityGroup = NVIC_PRIORITYGROUP_4` ➔ 4 bits Preemption Priority, 0 bits Subpriority (bắt buộc cho FreeRTOS).

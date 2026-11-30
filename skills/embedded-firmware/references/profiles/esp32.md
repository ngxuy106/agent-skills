# 📶 ESP32 Profile – Kỹ Nghệ Firmware Dòng ESP32 (Xtensa / RISC-V)

---

## 1. Bản Đồ Ngữ Cảnh Kỹ Thuật (Architecture & Memory Model)
- **Kiến trúc**: Xtensa Dual-Core (ESP32, S3) hoặc RISC-V Single-Core (ESP32-C3, C6).
- **Bộ nhớ**: Internal SRAM (DRAM cho dữ liệu, IRAM cho code/ISR) + External PSRAM (kết nối qua SPI/QSPI).
- **Chính sách cấp phát động (Heap Discipline)**:
  - Stack Wi-Fi, BLE và TCP/IP (LwIP) của ESP-IDF **bắt buộc sử dụng heap nội bộ**.
  - Quy tắc: Ứng dụng nghiệp vụ không tạo/hủy heap bừa bãi. Giám sát rò rỉ bộ nhớ định kỳ bằng `esp_get_free_heap_size()` và `heap_caps_get_minimum_free_size(MALLOC_CAP_INTERNAL)`.

---

## 2. Kỷ Luật Đa Nhân & FreeRTOS SMP (Dual-Core Concurrency)
- **Ghim Task vào Nhân (Task Pinning)**:
  - Core 0: Thường dành riêng cho Wi-Fi / Bluetooth / LwIP backend.
  - Core 1: Dành cho logic ứng dụng, điều khiển thời gian thực và sensor acquisition.
  - Dùng `xTaskCreatePinnedToCore(...)` thay vì `xTaskCreate(...)` để tránh task nhảy nhân gây cache miss.
- **Khóa Đồng Bộ SMP**:
  - Không thể vô hiệu hóa ngắt toàn cục bằng `cli()` đơn thuần vì có nhân thứ 2 đang chạy.
  - Bắt buộc dùng Spinlock của ESP-IDF:
    ```c
    static portMUX_TYPE my_spinlock = portMUX_INITIALIZER_UNLOCKED;
    taskENTER_CRITICAL(&my_spinlock);
    // Vùng găng đa nhân
    taskEXIT_CRITICAL(&my_spinlock);
    ```

---

## 3. Quản Trị Flash & Ngoại Vi
- **Hàm trong ISR**: Bắt buộc đặt thuộc tính `IRAM_ATTR` cho các hàm ngắt và hàm gọi từ ngắt nếu Flash cache bị vô hiệu hóa khi ghi NVS hoặc OTA.
- **NVS (Non-Volatile Storage)**: Luôn khởi tạo NVS và kiểm tra mã lỗi `ESP_ERR_NVS_NO_FREE_PAGES` để tự động xóa/phục hồi phân vùng.

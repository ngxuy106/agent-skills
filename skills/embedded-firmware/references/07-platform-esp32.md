# 07 – Platform Guide: ESP32 Family (Xtensa / RISC-V)

---

## 1. Dual-Core Task Pinning & Concurrency
- **Core 0**: Wi-Fi, BLE, TCP/IP (LwIP) protocol stack.
- **Core 1**: Real-time user application, sensors, motor/servo control.
- Use `xTaskCreatePinnedToCore()` to prevent task migration across cores (avoids cache invalidation overhead).
- Inter-core critical sections require `portMUX_TYPE` and `taskENTER_CRITICAL(&mux)`.

---

## 2. Memory Architecture & Heap Discipline
- **IRAM**: Place time-critical interrupt handlers and functions called while flash cache is disabled with `IRAM_ATTR`.
- **DRAM**: Internal byte-accessible SRAM for stacks and Wi-Fi buffers.
- **PSRAM**: External SPI RAM for large buffers (TinyML weights, display frames). Cannot be directly accessed by some DMA peripherals.

---

## 3. Flash & NVS Storage
- Always initialize NVS with `nvs_flash_init()`.
- Handle `ESP_ERR_NVS_NO_FREE_PAGES` and `ESP_ERR_NVS_NEW_VERSION_FOUND` by erasing and re-initializing partition.

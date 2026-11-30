# 💡 AVR Profile – Kỹ Nghệ Firmware Dòng AVR (8-bit ATmega/ATtiny)

---

## 1. Bản Đồ Ngữ Cảnh Kỹ Thuật (8-bit Harvard Architecture)
- **Kiến trúc**: Harvard tách rời Flash (Program Memory) và SRAM (Data Memory).
- **Kỷ luật bộ nhớ RAM giới hạn (Vài KB SRAM)**:
  - Tuyệt đối cấm `malloc`/`free`.
  - Chuỗi ký tự cố định và bảng tra cứu (Lookup tables) bắt buộc đẩy sang Flash bằng macro `PROGMEM` và đọc qua `pgm_read_byte()` / `pgm_read_word()`.
  - Chuỗi in debug dùng `F()` macro (nếu dùng Arduino Core) hoặc `PSTR()`.

---

## 2. Kỷ Luật Truy Cập 16-bit & Tính Nguyên Tử (16-bit Register Atomicity)
- Vi điều khiển 8-bit cần 2 chu kỳ lệnh để đọc/ghi thanh ghi 16-bit (như Timer1 `TCNT1`, `OCR1A`, `ICR1`, hoặc `ADC`).
- Nếu ngắt ISR xảy ra giữa byte thấp và byte cao, dữ liệu thanh ghi tạm (Temp register) sẽ bị ghi đè, dẫn đến giá trị rác.
- **Quy tắc bắt buộc**: Mọi thao tác đọc/ghi biến hoặc thanh ghi 16-bit ngoài ISR phải được bao bọc bởi `ATOMIC_BLOCK`:
  ```c
  #include <util/atomic.h>
  
  uint16_t read_timer_safe(void) {
      uint16_t val;
      ATOMIC_BLOCK(ATOMIC_RESTORESTATE) {
          val = TCNT1;
      }
      return val;
  }
  ```

---

## 3. Quản Trị Watchdog & Bẫy Khởi Động Lại (WDT Reset Loop Trap)
- Trên dòng AVR nâng cao (ATmega328P, Mega2560): Sau khi bị reset bởi Watchdog, cờ `WDRF` trong `MCUSR` bật và Watchdog vẫn tiếp tục chạy với chu kỳ ngắn nhất (16ms).
- Nếu không xóa ngay khi khởi động, vi điều khiển sẽ rơi vào vòng lặp reset vô tận (Bootloop).
- **Quy tắc bắt buộc**: Vô hiệu hóa WDT ngay từ đầu hàm `main()` hoặc đặt trong section `.init3`:
  ```c
  #include <avr/wdt.h>
  
  void disable_wdt_on_boot(void) __attribute__((naked)) __attribute__((section(".init3")));
  void disable_wdt_on_boot(void) {
      MCUSR = 0;
      wdt_disable();
  }
  ```

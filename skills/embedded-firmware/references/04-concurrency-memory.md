# 04 – Concurrency, Interrupts & Memory Safety

---

## 1. Concurrency Truths
- `volatile` **IS NOT ATOMIC** and provides zero hardware memory ordering. It only prevents compiler register caching.
- Concurrency primitives must be chosen per target:
  - **AVR 8-bit**: `ATOMIC_BLOCK(ATOMIC_RESTORESTATE)` for 16-bit register access.
  - **ARM Cortex-M**: C11 `<stdatomic.h>` with explicit memory orders (`memory_order_release`, `memory_order_acquire`) or PRIMASK critical sections.
  - **ESP32 Dual-Core SMP**: `portMUX_TYPE` spinlocks.

---

## 2. ISR Rules of Engagement
- **Duration**: ISR execution time must be bounded and minimal (< 10 µs ideal).
- **No Blocking**: Never call `delay()`, `printf()` blocking, mutex acquisition, or dynamic allocation in ISR context.
- **Priority Grouping**: Configure NVIC priority grouping correctly. On FreeRTOS, ensure interrupts calling `FromISR` APIs have a priority lower than or equal to `configMAX_SYSCALL_INTERRUPT_PRIORITY`.

---

## 3. Memory Safety & Stack Watermarking
- **Static First**: 100% static allocation for safety-critical and bare-metal systems.
- **ESP-IDF Managed Heap**: For Wi-Fi/BLE stacks requiring heap, monitor watermark using `esp_get_free_heap_size()`.
- **FreeRTOS Stack Watermark**: Monitor stack usage per task with `uxTaskGetStackHighWaterMark()`.

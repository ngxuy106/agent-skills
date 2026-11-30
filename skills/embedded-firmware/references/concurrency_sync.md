# ⚡ Đồng Bộ Hóa Đa Kiến Trúc & Ring Buffer Chuẩn (Concurrency & SPSC)

---

## 1. Phân Tích Lỗi Sai Khi Đồng Bộ Bằng Macro Đơn Lẻ
- `volatile` **KHÔNG** đảm bảo tính atomic và **KHÔNG** tạo memory barrier giữa các luồng.
- `__atomic_signal_fence` chỉ là compiler barrier, vô hiệu trước hardware memory reordering trên CPU out-of-order hoặc đa nhân (SMP).
- `uint8_t` chỉ atomic trên một số kiến trúc nhất định nếu bus và tập lệnh hỗ trợ byte-access đơn lẻ.

---

## 2. Ma Trận Lựa Chọn Cơ Chế Đồng Bộ Theo Nền Tảng

| Nền Tảng | Ngữ Cảnh Đồng Bộ | Cơ Chế Khuyến Nghị | Minh Họa Mã Nguồn |
| :--- | :--- | :--- | :--- |
| **AVR (8-bit)** | ISR $\leftrightarrow$ Main | `ATOMIC_BLOCK` (Lưu SREG) | `#include <util/atomic.h>`<br/>`ATOMIC_BLOCK(ATOMIC_RESTORESTATE) { ... }` |
| **ARM Cortex-M0+/M3/M4/M7** | ISR $\leftrightarrow$ Main | PRIMASK / C11 Atomics | `uint32_t primask = __get_PRIMASK();`<br/>`__disable_irq(); /* critical */ __set_PRIMASK(primask);` |
| **ESP32 (Dual-core SMP)** | Task $\leftrightarrow$ Task / ISR | Spinlock / PortMUX | `portMUX_TYPE mux = portMUX_INITIALIZER_UNLOCKED;`<br/>`taskENTER_CRITICAL(&mux); ... taskEXIT_CRITICAL(&mux);` |
| **RP2040 (Dual Cortex-M0+)** | Core 0 $\leftrightarrow$ Core 1 | Hardware Spinlock / SIO FIFO | `spin_lock_t *lock = spin_lock_init(num);`<br/>`uint32_t save = spin_lock_blocking(lock); ... spin_unlock(lock, save);` |
| **Mọi MCU + FreeRTOS** | ISR $\rightarrow$ Task | Queue / Direct to Task Notify | `vTaskNotifyGiveFromISR(task_handle, &xHigherPriorityTaskWoken);`<br/>`portYIELD_FROM_ISR(xHigherPriorityTaskWoken);` |

---

## 3. Bộ Đệm Vòng SPSC Chuẩn Ngữ Nghĩa C11 (Producer: ISR, Consumer: Task)

```c
#ifndef SPSC_RING_BUF_H
#define SPSC_RING_BUF_H

#include <stdint.h>
#include <stdbool.h>

#if defined(__STDC_VERSION__) && (__STDC_VERSION__ >= 201112L) && !defined(__STDC_NO_ATOMICS__)
  #include <stdatomic.h>
  #define ATOMIC_UINT16 _Atomic uint16_t
  #define ATOMIC_LOAD(ptr, order) atomic_load_explicit(ptr, order)
  #define ATOMIC_STORE(ptr, val, order) atomic_store_explicit(ptr, val, order)
#else
  #define ATOMIC_UINT16 volatile uint16_t
  #define ATOMIC_LOAD(ptr, order) (*(ptr))
  #define ATOMIC_STORE(ptr, val, order) do { *(ptr) = (val); } while(0)
#endif

#define SPSC_BUF_SIZE 64U // Lũy thừa của 2

typedef struct {
    uint8_t buffer[SPSC_BUF_SIZE];
    ATOMIC_UINT16 head; // Producer cập nhật
    ATOMIC_UINT16 tail; // Consumer cập nhật
} spsc_ring_buf_t;

static inline void spsc_init(spsc_ring_buf_t *q) {
    ATOMIC_STORE(&q->head, 0U, memory_order_relaxed);
    ATOMIC_STORE(&q->tail, 0U, memory_order_relaxed);
}

// Gọi duy nhất từ Producer (ví dụ ISR)
static inline bool spsc_push(spsc_ring_buf_t *q, uint8_t byte) {
    uint16_t h = ATOMIC_LOAD(&q->head, memory_order_relaxed);
    uint16_t t = ATOMIC_LOAD(&q->tail, memory_order_acquire);
    if ((uint16_t)(h - t) >= SPSC_BUF_SIZE) {
        return false; // Bộ đệm đầy
    }
    q->buffer[h & (SPSC_BUF_SIZE - 1U)] = byte;
    ATOMIC_STORE(&q->head, (uint16_t)(h + 1U), memory_order_release);
    return true;
}

// Gọi duy nhất từ Consumer (ví dụ Main Loop / FreeRTOS Task)
static inline bool spsc_pop(spsc_ring_buf_t *q, uint8_t *byte) {
    uint16_t t = ATOMIC_LOAD(&q->tail, memory_order_relaxed);
    uint16_t h = ATOMIC_LOAD(&q->head, memory_order_acquire);
    if (h == t) {
        return false; // Bộ đệm rỗng
    }
    *byte = q->buffer[t & (SPSC_BUF_SIZE - 1U)];
    ATOMIC_STORE(&q->tail, (uint16_t)(t + 1U), memory_order_release);
    return true;
}

#endif // SPSC_RING_BUF_H
```

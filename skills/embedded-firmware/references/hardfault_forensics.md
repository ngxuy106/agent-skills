# 🔬 Khám Nghiệm Sự Cố HardFault Chuyên Sâu (Crash Forensics)

---

## 1. Trích Xuất Khung Ngăn Xếp Khi Bị Ngoại Lệ (Stack Frame Extraction)

Khi vi điều khiển ARM Cortex-M rơi vào `HardFault_Handler`, CPU tự động đẩy 8 thanh ghi vào ngăn xếp (MSP hoặc PSP). Bắt buộc phải xác định ngăn xếp nào đang hoạt động dựa trên mã `EXC_RETURN` trong thanh ghi `LR`.

```c
// naked handler bảo đảm không làm biến dạng ngăn xếp trước khi đọc
__attribute__((naked)) void HardFault_Handler(void) {
    __asm volatile (
        "tst lr, #4 \n"              // Kiểm tra bit 2 của EXC_RETURN
        "ite eq \n"
        "mrseq r0, msp \n"           // Nếu bit 2 = 0 -> Context nằm ở MSP
        "mrsne r0, psp \n"           // Nếu bit 2 = 1 -> Context nằm ở PSP
        "mov r1, lr \n"              // r1 = EXC_RETURN
        "b HardFault_Handler_C \n"   // Nhảy sang hàm C phân tích
    );
}

typedef struct {
    uint32_t r0, r1, r2, r3, r12, lr, pc, psr;
} fault_stack_frame_t;
```

---

## 2. Quy Trình 5 Bước Đọc Thanh Ghi Khám Nghiệm Sự Cố

1. **Đọc Địa Chỉ Lệnh Gây Sự Cố (`PC`)**: `frame->pc` trỏ thẳng tới dòng mã C/ASM gây ra lỗi.
2. **Đọc Thanh Ghi `HFSR` (HardFault Status Register)**:
   - Nếu `HFSR & (1UL << 30)` (**FORCED**): Lỗi ban đầu là BusFault, MemManage hoặc UsageFault nhưng do chưa bật Handler riêng nên leo thang thành HardFault. Lập tức đọc tiếp `CFSR`.
3. **Phân Tích `CFSR` (Configurable Fault Status Register)**:
   - **MemManage Fault** (`CFSR & 0xFF`): Vi phạm quyền truy cập vùng nhớ bảo vệ MPU hoặc thực thi mã trên vùng XN (Execute Never).
   - **BusFault** (`(CFSR >> 8) & 0xFF`):
     - `PRECISERR` (bit 9): Ghi/đọc địa chỉ cấm. **CHỈ TIN TƯỞNG `SCB->BFAR` KHI `BFARVALID` (bit 15) BẬT**.
     - `IMPRECISERR` (bit 10): Bus write buffer bị lỗi trễ. Địa chỉ PC trỏ sai lệnh tiếp theo; phải rà soát các thao tác DMA hoặc ghi peripheral trước đó.
   - **UsageFault** (`(CFSR >> 16) & 0xFFFF`):
     - `UNDEFINSTR` (bit 16): Opcode rác (thường do con trỏ hàm sai hoặc tràn stack đè hỏng mã).
     - `INVSTATE` (bit 17): Cố chạy ARM code thay vì Thumb mode (bit LSB của con trỏ hàm = 0).
     - `UNALIGNED` (bit 24): Truy cập lệch byte (chỉ xảy ra khi bật cờ `UNALIGN_TRP` trong `SCB->CCR`).
     - `DIVBYZERO` (bit 25): Chia cho 0 (chỉ xảy ra khi bật cờ `DIV_0_TRP` trong `SCB->CCR`).
4. **Kiểm Tra Địa Chỉ Vi Phạm**:
   - Nếu `BFARVALID`: Đọc `SCB->BFAR` (địa chỉ gây lỗi Bus).
   - Nếu `MMFARVALID`: Đọc `SCB->MMFAR` (địa chỉ gây lỗi MPU).
5. **Đọc `SHCSR` (System Handler Control and State Register)**: Xác định ngoại lệ nào đang Active.

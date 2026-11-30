# 08 – Autonomous Debugging & Fault Analysis

---

## 1. Compiler Error Diagnostic Loop
1. Run build and capture complete stderr/stdout.
2. Locate the first root-cause error (ignore cascading warnings).
3. Check header inclusion, type signatures, and linker undefined references.
4. Apply surgical fix to target file only.
5. Recompile to verify exit code 0.

---

## 2. HardFault Forensics (ARM Cortex-M)
- Inspect `EXC_RETURN` (bit 2) to determine whether stack frame is on `MSP` or `PSP`.
- Read stacked registers: `r0-r3, r12, lr, pc, xPSR`. `frame->pc` points to the faulting instruction.
- Check `HFSR`: Bit 30 (`FORCED`) means an unhandled UsageFault/BusFault escalated.
- Check `CFSR`:
  - `PRECISERR`: Access to illegal address. Read `SCB->BFAR` only if `BFARVALID` (bit 15) is set.
  - `IMPRECISERR`: Asynchronous write buffer error. Trace back recent DMA or peripheral register writes.
  - `UNALIGNED`: Pointer alignment fault (if `UNALIGN_TRP` enabled).
  - `DIVBYZERO`: Division by zero (if `DIV_0_TRP` enabled).

---

## 3. Watchdog & Reset Reason Analysis
- Never refresh watchdog unconditionally in `main()` while tasks are hung.
- Upon boot, check reset flags (e.g. `RCC->CSR` on STM32, `esp_reset_reason()` on ESP32) to distinguish power-on, brownout, or watchdog timeout.

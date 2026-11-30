# 05 – Performance Engineering & Profiling

---

## 1. Measurable Engineering Metrics
Never optimize by intuition. Measure before and after against concrete requirements:

| Metric | Target / Unit | How to Measure |
| :--- | :--- | :--- |
| **CPU Utilization** | % of total cycles | FreeRTOS RunTimeStats / DWT->CYCCNT |
| **RAM Usage** | Total bytes allocated | Linker MAP file / heap_caps_get_free_size |
| **Flash Usage** | Total code bytes | `size` CLI tool (.text + .data) |
| **Task / ISR Latency**| Microseconds (µs) | Logic analyzer toggling GPIO pin |
| **Sampling Jitter** | Standard deviation (µs) | Timer capture or oscilloscope |
| **Throughput** | Bytes/sec or Frames/sec | Communication benchmark counter |

---

## 2. Floating-Point vs. Fixed-Point
- Cortex-M0/M0+/M3 have no hardware FPU; float operations are emulated in software (huge latency).
- On Cortex-M4F/M7 (single-precision FPU only): Using double constants (e.g. `3.1415` without `f`) triggers software double emulation. Always append `f` (e.g. `3.1415f`).
- For high-speed digital filtering on integer cores, use Q15 or Q31 fixed-point math (`CMSIS-DSP`).

---

## 3. DMA & Double Buffering
- Use double buffering (`ping-pong` buffers) for high-rate continuous streams (ADC audio, SPI display).
- While DMA transfers Buffer A, CPU processes Buffer B, achieving zero dropped samples.

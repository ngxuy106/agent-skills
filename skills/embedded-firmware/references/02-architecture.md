# 02 – Embedded Firmware Architecture & Clean Layering

---

## 1. Architectural Layers & Boundaries

```text
Application Layer       (Business logic, FSM, control algorithms, TinyML)
       │
Service Layer           (Filtering, telemetry dispatch, circular buffering, state sync)
       │
Hardware Abstraction    (Abstract sensor/actuator interfaces, bus interfaces)
       │
MCU Driver Layer        (STM32 HAL/LL, ESP-IDF drivers, CMSIS registers)
       │
Physical Hardware       (Sensors, actuators, transceivers, MCU peripherals)
```

---

## 2. Architecture Selection Matrix

| Pattern | Best Used When | Trade-Offs & Constraints |
| :--- | :--- | :--- |
| **Bare-metal Super Loop** | Simple, sequential tasks (< 3 peripherals), hard real-time predictability. | Low RAM overhead, but long tasks increase loop latency. |
| **Interrupt-Driven FSM** | Event-driven response, low power sleep between events. | Non-blocking execution required in all state transitions. |
| **FreeRTOS / RTOS** | Multiple concurrent tasks, networking (Wi-Fi/BLE), background processing. | Context switch overhead, stack memory per task, potential priority inversion. |
| **DMA-Driven Pipeline** | High-throughput streaming (ADC audio, SPI display, UART telemetry). | Zero CPU load during transfer, but requires cache coherency management. |

---

## 3. Layer Separation Rules
- Application logic (`src/logic/`) must remain **100% pure ANSI C** with zero MCU register headers to allow compilation on PC for Tier-1 host unit testing.
- Hardware dependencies must be injected via function pointer structures or abstract BSP interfaces.

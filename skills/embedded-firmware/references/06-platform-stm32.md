# 06 – Platform Guide: STM32 Family (ARM Cortex-M)

---

## 1. Clock Tree & Bus Prescalers
- **APB1 vs APB2**:
  - APB1 (Low speed): USART2/3, I2C1/2, SPI2/3, TIM2..TIM5.
  - APB2 (High speed): USART1/6, SPI1, ADC1, TIM1/TIM8.
- **Timer Multiplier Rule**: If APB prescaler != 1, timer clock frequency is $2 \times$ APB bus clock.
- **Baudrate Calculation**: Baudrate depends on the exact bus clock feeding the USART, not simply `SystemCoreClock`.

---

## 2. DMA Streams, Channels & Cache Maintenance
- **STM32F4/F7/H7 DMA**: DMA1 is connected only to APB1 peripherals; DMA2 connects to APB2 and supports Memory-to-Memory.
- **Cortex-M7 D-Cache**:
  - SRAM1/SRAM2 or AXI SRAM: Call `SCB_CleanDCache_by_Addr()` prior to DMA TX.
  - Call `SCB_InvalidateDCache_by_Addr()` after DMA RX.

---

## 3. CubeMX `.ioc` Parser Rules
- Read pin assignments, RCC crystal frequencies, and NVIC priority group directly from `.ioc` file.
- For FreeRTOS on STM32, NVIC Priority Grouping **MUST be configured as 4 preemption bits** (`NVIC_PRIORITYGROUP_4`).

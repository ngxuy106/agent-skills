# ESP32 Deep Engineering Profile

Record exact SoC family/revision (e.g. ESP32-S3), module code, board revision, ESP-IDF/Arduino version, target config, sdkconfig and partition table.

## GPIO and memory
Check strapping pins, input-only pins, flash/PSRAM pins, USB/JTAG/UART use, ADC/RTC capabilities and schematic. Verify GPIO matrix and peripheral restrictions for exact chip. DMA memory capabilities, internal RAM, PSRAM, IRAM/DRAM placement and alignment must be checked; PSRAM is not universally suitable for DMA.

## ESP-IDF/FreeRTOS
Prefer ESP-IDF APIs for production ESP-IDF projects. Do not mix incompatible framework versions. Core count and SMP behavior differ among variants. Task pinning is not inherently faster; analyze affinity, cross-core locks, interrupt allocation and watchdog constraints.

## IRAM-safe ISR
IRAM attribute on handler alone is insufficient: called code, constants and accessed data must also satisfy placement requirements. Keep ISR bounded and defer work.

## ADC/power
Check attenuation, calibration, input range, source impedance and noise. Raw ADC counts are not calibrated voltage. Review task/interrupt watchdog, brownout, sleep and wake constraints; do not disable watchdog to hide stalls.

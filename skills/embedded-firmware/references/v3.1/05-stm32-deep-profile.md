# STM32 Deep Engineering Profile

Record full orderable part number, package, silicon revision, board revision, datasheet/reference manual/errata revisions.

## Clock tree
Derive SYSCLK, HCLK, PCLK1/PCLK2, timer kernel clocks, ADC/USB/PLL clocks and Flash wait states from exact family documentation and project clock config. Do not blindly apply APB timer x2 across families; timer kernel clocks/muxes differ.

## Pin/peripheral
Check package bond-out, alternate function, boot/strapping, oscillator, debug, USB and analog constraints. Record port/pin, AF, electrical limit and schematic net. A GPIO label alone is insufficient.

## HAL/LL/register
Use HAL for maintainability unless overhead/feature requires otherwise. LL/register code needs evidence and documented ownership. Avoid double initialization. Follow register access and flag-clear semantics.

## IRQ/DMA
Verify IRQ priorities/grouping, RTOS syscall ceiling, DMA request/channel/stream for exact family. F1 mappings do not generalize to F4/G4/H7.

Preserve SWD/JTAG. Option bytes, RDP, boot configuration and flash protection require explicit approval and recovery plan.

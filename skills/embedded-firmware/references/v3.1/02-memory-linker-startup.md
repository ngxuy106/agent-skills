# Memory, Linker, Startup and Boot

Use exact MCU documentation, linker script, startup source, ELF/map, RTOS stack sizes and target measurements.

Account separately for Flash (text/rodata, bootloader, OTA slots, NVS), SRAM regions (data/bss, heap, stacks, DMA buffers), external RAM/PSRAM and reserved regions. Respect linker aliases/overlays; do not naïvely sum overlapping regions.

## Stack/heap
Prefer static allocation for critical objects when justified. Estimate stack from call depth and nesting, then measure watermark under stress; watermark covers tested paths only. Define allocator, fragmentation risk and allocation-failure behavior. Review recursion, large locals and formatted I/O.

## Startup/linker
Do not alter vector table, startup, linker layout, boot header or partition table without explicit approval. Verify vector address, reset handler, data copy, BSS zeroing, constructors, clock initialization and watchdog interaction. For OTA/bootloader validate image offsets, partitions, rollback and power-loss behavior from official docs.

Report capacity/used/reserved/margin/evidence for each memory region. Unknown values remain UNKNOWN.

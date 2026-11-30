# DMA, Cache and Peripheral Ownership

Before DMA, verify exact reference manual details: controller/request mapping, transfer widths, DMA-accessible memory, alignment/length, completion/error semantics and cache coherency. Not all RAM is DMA-accessible; do not apply cache maintenance on MCUs without the relevant cache.

## Ownership
Define whether CPU or DMA owns each buffer. CPU must not modify a DMA-read buffer or consume DMA-written data before completion/ownership transfer. Use double buffering/descriptors only when justified.

## Cache
On cache-equipped systems follow vendor clean/invalidate, cache-line alignment and barrier rules. Avoid invalidating unrelated dirty data sharing a line. Consider non-cacheable regions if supported. Document cache-line size and memory attributes from authoritative sources.

## Peripheral state machine
Use explicit IDLE, CONFIGURED, ACTIVE, COMPLETE, ERROR, ABORTING states. Define timeout, transfer error, cancel and late-interrupt behavior. Clear flags exactly as reference manual specifies.

Tests: alignment/boundary lengths, zero/max length, DMA error, timeout, abort/restart, sustained transfer under CPU load, buffer lifetime and cache cases where relevant.

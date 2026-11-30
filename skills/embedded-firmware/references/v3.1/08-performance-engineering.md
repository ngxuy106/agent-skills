# Performance Engineering

1. Establish functional baseline.
2. Capture target/build identity.
3. Measure on same board/config/workload.
4. Identify dominant cost with profiler/counters/instrumentation.
5. Propose change and trade-offs.
6. Obtain approval.
7. Implement and run regression.
8. Repeat measurements comparably.
9. Report gains and regressions.

Metrics: CPU load, Flash, static RAM, heap peak/fragmentation, stack watermark, execution distribution, interrupt/task latency, sampling jitter, throughput and energy/current if measurable.

Compare `-Os`, `-O2`, `-O3`, LTO, float/fixed point, polling/IRQ/DMA, copy/zero-copy only with measurements and numerical/ownership analysis. Include sample count, mean, median, p95, max observed. Max observed is not proven WCET. Host timings are not MCU timings.

A performance claim is VERIFIED only with reproducible measurements and build identity.

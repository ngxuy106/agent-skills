# Real-Time Engineering

For each activity define period, deadline, release jitter, execution time, blocking time, response-time requirement and consequence of a missed deadline. Classify hard/firm/soft real-time.

Response-time reasoning must include execution, blocking, higher-priority interference, release jitter and interrupt overhead under stated scheduling assumptions. Average execution time is not WCET.

Measure with target timer/cycle counter or GPIO instrumentation. Report sample count, mean, median, p95/p99 when statistically meaningful, max observed, build flags, clock and workload. Separate ISR time, task wake latency, end-to-end sensor-to-actuator latency and jitter.

Bound critical sections and lock hold times. Avoid blocking calls in deadline-critical paths. Define numeric acceptance limits before implementation; ask user if absent. Never invent timing guarantees.

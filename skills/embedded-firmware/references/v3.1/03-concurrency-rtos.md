# Concurrency, ISR and RTOS Engineering

For every shared object document execution contexts, writer/reader, ownership transfer, lifetime, atomicity and protection.

## ISR
Keep bounded and short. Do not block, sleep, allocate, log heavily, use filesystem/network or call task-only APIs. Use only documented ISR-safe APIs (e.g. RTOS FromISR variants). Defer work to task via queue/notification/semaphore or proven buffer. Respect Cortex-M RTOS syscall priority thresholds.

## Synchronization
- Task-task resource ownership: mutex when needed; define lock order and timeout.
- Event delivery: queue/event group/semaphore/task notification according to semantics.
- ISR-task: ISR-safe primitive or carefully proven SPSC/critical-section design.
- Short register/state protection: target-specific critical section.
- Atomics: verify compiler/architecture support and lock-free behavior if used in ISR.

## SPSC
Exactly one producer and one consumer. Define full/empty policy, overflow count, capacity and element ownership. `volatile` alone is insufficient. With C11/C++ atomics, producer publishes data before release-store head; consumer acquire-loads head before reading; consumer release-stores tail and producer acquire-loads tail. Check wraparound and integer width. If unsupported/not lock-free, use documented platform critical section.

## RTOS
For each task record priority rationale, period/deadline, WCET estimate, blocking sources, stack, queue depth, affinity and watchdog policy. Do not pin tasks or assign priorities by habit.

Tests: queue overflow, simultaneous producer/consumer, timeout/cancel, deadlock/priority inversion, stack watermark and ISR-to-task latency.

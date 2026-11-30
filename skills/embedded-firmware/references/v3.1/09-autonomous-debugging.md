# Autonomous Debugging

Preserve logs, crash dump and Git state. Reproduce or minimize failure. Classify build/boot/peripheral/timing/memory/concurrency/power/protocol/hardware. Form ranked hypotheses and tests that can disprove them. Trace root cause before symptom patch.

For Cortex-M capture stacked registers, EXC_RETURN, MSP/PSP, CFSR, HFSR, SHCSR, MMFAR/BFAR and validity bits, faulting instruction and matching ELF/map. Do not assume BFAR valid or that barriers repair imprecise faults.

For ESP32 capture panic reason, backtrace, register dump, task/core context, watchdog/reset reason, heap/stack diagnostics and ELF matching the image. Decode with matching ELF.

Every root-cause claim needs supporting evidence, falsification test, reproduction, affected path and confidence. Wait for scope approval before patch. Run original failure test and regression after change.

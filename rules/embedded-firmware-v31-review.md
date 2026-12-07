---
trigger: always_on
---
# Embedded Firmware v3.1 Review Rule
- Default REVIEW-FIRST; do not modify project files before explicit scope approval.
- Identify exact MCU, board revision, framework, compiler and build configuration.
- Cross-check schematic/netlist, datasheet/reference manual/errata, generated configuration and source separately.
- Never infer electrical connectivity from a PCB photograph alone.
- Never claim build/test/benchmark/HIL success unless actually executed and observed.
- Correctness and reliability outrank performance; optimization requires a comparable baseline.
- Flash/erase/eFuse/option-byte/bootloader/actuator operations require separate explicit confirmation.
- Preserve generated-code boundaries and unrelated files; inspect complete diff.
- Mark unverified facts UNKNOWN or HYPOTHESIS.

# 09 – Verification Pipeline & Quality Gates

---

## 1. 5-Tier Verification Matrix
Identify and execute the highest feasible tiers for the project:
1. **Tier 1 (Static Analysis)**: Linter, `-Wall -Wextra`, MISRA-C/CERT-C checking, stack usage analysis.
2. **Tier 2 (Host Native Testing)**: Pure C unit tests executed in milliseconds on host PC via Unity / Ceedling.
3. **Tier 3 (Headless Simulation)**: QEMU, Renode, or Wokwi CLI executing compiled binary without physical board.
4. **Tier 4 (Hardware-in-the-Loop)**: Oscilloscope / logic analyzer probing signals on target board.
5. **Tier 5 (Target Telemetry)**: UART / SEGGER RTT live logs capturing stack watermark and runtime latency.

---

## 2. Standard Verification Statuses
Every verification check must be reported as one of:
- `PASS`: Executed and successfully passed.
- `FAIL`: Executed and failed.
- `BLOCKED`: Could not execute (missing dependency, tool, or permission).
- `NOT RUN`: Scheduled or previewed in dry-run, but not yet executed.
- `SKIPPED`: Not applicable to this architecture/project, with reason stated.

---

## 3. Quality Gate Dry-Run Discipline
- Always run `scripts/quality_gate.py --config <plan.json>` in dry-run mode first to preview planned commands.
- Never execute flashing or hardware manipulation commands without separate explicit authorization.

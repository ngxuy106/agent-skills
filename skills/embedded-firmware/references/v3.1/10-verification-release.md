# Verification, Regression, CI and Release

Use applicable layers:
1. Compiler warnings/static checks.
2. Host-native unit tests for pure logic.
3. Simulation/fakes/error injection.
4. Target integration/HIL.
5. Field/soak telemetry.

Record PASS/FAIL/BLOCKED/NOT RUN/SKIPPED with reason. Test nominal, boundary, invalid input, timeout, overflow, reset/restart, link loss, concurrency and power interruption where relevant.

Record commit, dirty state, runner OS, toolchain version, exact command, exit code, artifact identity and test summary. Build Debug/Release and supported targets only.

Release checklist: acceptance criteria met; correct MCU/board; reproducible Release build; static checks reviewed; relevant tests pass; Flash/RAM/stack budgets checked; timing/power claims measured or marked unverified; image checksum/build metadata recorded; rollback/recovery documented; no unauthorized hardware operation.

Apply Selective Host-Side TDD (required for HAL-decoupled pure logic, exempt for raw register/BSP init) and the Two-Stage Review Gate (Spec/Hardware Compliance → Embedded Code Quality & Safety) per `12-superpowers-discipline.md`.

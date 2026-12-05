# Superpowers Engineering Discipline (Embedded Adaptation)

Execution discipline adapted for STM32/ESP32 firmware engineering, inspired by `obra/superpowers` (Jesse Vincent, commit `22f0b46`). All rules below operate **under** the L0–L4 Review-First Contract and P0–P3 Priority Hierarchy in `SKILL.md`.

---

## 1. Iron Laws (Non-Negotiable)

1. **No Code Before Grounding & Plan (L0/L1):** Never edit source files before identifying MCU/board/toolchain and getting explicit `L2` scope approval.
2. **No Fix Without Root Cause:** Never patch symptoms. Capture logs/fault registers, reproduce or minimize, form a falsifiable hypothesis, and verify root cause first.
3. **No Completion Claim Without Fresh Verification:** Never claim `PASS`, "fixed", or "verified" without running the actual build/test command in the current state and reading its full output (warnings, errors, summary, exit code).
4. **No Blind TDD on Bare Hardware:** Apply TDD where it compounds quality (pure logic on host), not as theater on raw register bring-up.
5. **No Silent Hardware Risk:** Never infer electrical connectivity from a photo alone, and never run flash/erase/eFuse/actuator commands without `CONFIRM HARDWARE OP`.

---

## 2. Anti-Rationalization Red Flags

If you catch yourself thinking any of these, **STOP** and return to the workflow:

| Rationalization | Embedded Reality |
| :--- | :--- |
| *"It's just a 2-line register/flag tweak, skip grounding."* | Wrong bitmask, clock mux, or GPIO alternate function can brick peripherals or damage hardware. Verify datasheet/netlist first. |
| *"Build exited 0, so the fix works."* | Compilation proves syntax/linking only — not timing, ISR safety, DMA coherency, or runtime correctness. Mark `[BUILD VERIFIED]`, not `[TESTED]`. |
| *"Let me try one quick patch to see if the HardFault goes away."* | Shotgun patching hides race conditions and corrupts crash evidence. Read CFSR/BFAR/backtrace first. |
| *"It's embedded C, so we can't unit test it."* | State machines, parsers, ring buffers, CRC, PID, and protocol logic can and must be tested on host with HAL seams. |
| *"The plan is obvious, I'll just edit all files at once."* | Unscoped multi-file edits break generated-code boundaries and make rollback painful. Present micro-steps and get L2 approval. |

---

## 3. 4-Phase Systematic Debugging & 3-Strike Circuit Breaker

When `Classification = DEBUG`, execute strictly in order:
1. **Observe & Preserve:** Save logs, fault registers (`CFSR`/`HFSR`/`BFAR`/ESP32 backtrace), Git state, and exact reproduction steps before touching anything.
2. **Ground Against Truth:** Cross-check failing path against datasheet, errata, schematic/netlist, linker map, and startup/clock config.
3. **Hypothesize & Falsify:** Rank 1–3 hypotheses. Design the smallest observation or host/instrumented test that can *disprove* the top hypothesis.
4. **Minimal Fix & Regression:** After L2 approval, apply the smallest root-cause fix and run both the original failing reproducer and regression checks.

> **3-Strike Circuit Breaker:** If **3 distinct, intentional fixes** targeting the same root cause still fail, **STOP patching**. Summarize hypotheses tried, observed evidence, and logs, then question architectural or hardware assumptions (clock tree, power rail, DMA cacheability, stack overflow, silicon errata) with the user.

---

## 4. Selective Host-Side TDD (HAL-Decoupled Logic)

Use strict **Red → Green → Refactor** on host (`gcc`/`clang` + Unity/CMock/Catch2/pytest) based on code layer:

| Code Layer | TDD Policy | Verification Method |
| :--- | :--- | :--- |
| **Pure logic & middleware** (FSM, protocol parser, SPSC ring buffer, CRC, filter/PID, scheduler math) | **Required** (write failing host test first → minimal code to pass → refactor) | Host unit tests + boundary/fuzz/overflow cases |
| **Driver logic with HAL seam** (sensor state machine, retry/timeout handling) | **Recommended** via mock/fake HAL interface | Host tests with fault injection (timeout, NACK, corrupt frame) |
| **Low-level BSP / Register init / Startup / Linker** | **Exempt from TDD** | Datasheet bitfield audit + compiler warnings + ELF/map check + target/HIL verification |

---

## 5. Micro-Step Implementation Plans (Phase 5 → L2)

Before requesting `APPROVE IMPLEMENTATION`, break multi-file or non-trivial changes into atomic steps:
- **Step ID & Goal:** One clear responsibility per step.
- **Exact File Scope:** Files to create/modify (explicitly note generated-code regions to preserve).
- **Verification Command:** Exact host test, build target, or static check proving the step succeeded.
- **Rollback Boundary:** Confirm clean rollback via `git diff` / isolated patch.

---

## 6. Two-Stage Review Gate (Phase 7–8)

Before presenting final completion, run **two separate review passes** in order:
1. **Stage 1 — Spec & Hardware Compliance:**
   - Matches approved L2 scope only; no untouched files or generated-code regions broken.
   - Pinout, clock, electrical limits, and Flash/RAM/stack/WCET budgets verified or explicitly labeled `[UNKNOWN]`.
   - Every requirement and edge case covered (no `TODO`, stubs, or silent error swallowing).
2. **Stage 2 — Embedded Code Quality & Safety:**
   - No undefined behavior, implicit narrowing, or missing `volatile`/atomics/memory barriers.
   - ISR-safe calls only, bounded loops, DMA alignment/D-Cache maintenance checked.
   - Clean compiler output and fresh verification evidence attached.

**Review Mode Selection:**
- **Single-file / low-risk change:** Run Stage 1 & Stage 2 as a structured internal self-audit (fast, low token overhead).
- **Multi-file or high-risk change** (concurrency/ISR, DMA/cache, linker/memory, safety interlocks): Dispatch an independent read-only subagent review when the host harness supports it (see `references/harness-adapter.md`).

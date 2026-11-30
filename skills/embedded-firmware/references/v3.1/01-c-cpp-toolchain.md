# Deep C/C++ and Toolchain Engineering

Record compiler/version, target triple, MCU, language standard, ABI, optimization/LTO flags, linker script, startup/runtime library, exception/RTTI policy and warning policy. Preserve project choices unless approved.

## Correctness
- Avoid undefined behavior: invalid shifts, signed overflow, out-of-bounds access, uninitialized reads, invalid pointer lifetime, strict-aliasing violations and data races.
- Use fixed-width integers for protocol/register fields; document units, range and signedness.
- Validate before narrowing casts. Make conversions explicit.
- `volatile` is for observable accesses (e.g. memory-mapped registers); it is not atomicity or synchronization.
- Do not rely on packed structs/bit-fields for wire/register layouts without documented ABI, alignment and endianness.
- Define API ownership, lifetime, range, units and concurrency contract.
- Bound peripheral waits with timeout or prove they cannot block indefinitely.

## Compiler/linker
- Use warnings appropriate to compiler; promote selected high-value warnings after baseline cleanup.
- `-O3` is not automatically better than `-O2` or `-Os`; benchmark final linked image.
- LTO changes size, timing and debug visibility; validate release ELF/map.
- Do not enable fast-math, disable strict aliasing or change ABI flags without numerical/compatibility analysis.
- Inspect map/ELF, not source-only estimates.
- C++ standard library availability and allocation behavior depend on embedded runtime.

## Static analysis
Use compiler warnings, cppcheck/clang-tidy/clang analyzer where supported, and MISRA-C/CERT-C checks when risk warrants. Host tests may use ASan/UBSan/TSan if supported. Triage findings; do not auto-fix blindly.

Checklist: no known UB; explicit conversions; API contracts; error paths tested; compiler flags recorded; final map/ELF reviewed.

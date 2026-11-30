# 03 – C/C++ Code Quality & Error Management

---

## 1. Scope-Complete Code (No Stubs / No Placeholders)
- Every function, driver initialization, and interrupt handler must contain full, runnable implementation code.
- Strictly prohibited: `// TODO: Implement later`, `/* code goes here */`, or empty functions without error handling.

---

## 2. Fixed-Width Types & Explicit Casting
- Always include `<stdint.h>` and `<stdbool.h>`.
- Use explicit sizing: `uint8_t`, `int16_t`, `uint32_t`. Avoid bare `int` or `long` whose size varies across 8/16/32-bit MCUs.
- Constant literals: Add suffix `U` for unsigned integers (e.g. `1U << 4U`) per MISRA-C Rule 7.2.
- Narrowing expressions must be explicitly cast: `uint8_t val = (uint8_t)(reg_32 & 0xFFU);`.

---

## 3. Bounded Loops & Timeout Protection
- Every loop checking hardware status registers must have a finite, decrementing timeout counter:
  ```c
  uint32_t timeout = 100000U;
  while ((I2C1->SR1 & I2C_SR1_RXNE) == 0U) {
      if (--timeout == 0U) {
          return STATUS_TIMEOUT;
      }
  }
  ```

---

## 4. Error Codes & Propagation
- Functions that can fail must return a status enum (`status_t` with `STATUS_OK = 0`, `STATUS_ERR_TIMEOUT`, etc.).
- Never discard return values of driver calls without an intentional `(void)` cast.

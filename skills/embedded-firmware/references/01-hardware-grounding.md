# 01 – Hardware Grounding & Evidence-Based Verification

---

## 1. Non-Negotiable Grounding Rules
- **Zero Hallucination**: Never guess pins, clock trees, register bitmasks, DMA channel mappings, or voltage ratings.
- **Evidence Classification**:
  - `VERIFIED`: Directly proved by project source, exact schematic, KiCad netlist, official datasheet, or measurement.
  - `INFERRED`: Plausible deduction supported by context (e.g. standard BluePill pinout) but not conclusively verified.
  - `UNKNOWN`: Missing or contradictory information. **Agent must stop and ask** if this blocks implementation.
  - `TESTED`: Actually exercised by a specific build, test runner, or bench measurement (must cite exit code / result).

---

## 2. Datasheets vs. Reference Manuals
- **Datasheet (DS)**: Use for pinouts, package pin numbers, absolute electrical ratings ($V_{DD}$, $I_{max}$), DC characteristics ($V_{IL}, V_{IH}$), and clock oscillator limits.
- **Reference Manual (RM)**: Use for internal peripheral architecture, register bit definitions, clock tree dividers, DMA request multiplexing, and interrupt vector tables.
- **Rule**: When citing a specification, record the exact Document Name, Revision, Section, and Page Number.

---

## 3. Handling Incomplete Project Data
- If the user provides a schematic image or code snippet without a datasheet:
  - Do NOT synthesize pin connections based on web memories.
  - Extract what is explicitly visible, tag any deductions as `[INFERRED]`, and list all unverified assumptions under `[UNKNOWN]`.

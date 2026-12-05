---
name: embedded-firmware
description: >-
  Embedded Firmware Engineer v3.2 (Full Engineering, Superpowers-Enhanced) portable across
  Google Antigravity and OpenAI Codex. Combines Deep C/C++ Engineering, 4-Phase Systematic
  Debugging, Selective Host-Side TDD, Two-Stage Review, and Real-Time Systems for STM32 and ESP32.
  Operates on strict L0-L4 permission contract (Review-First), Iron Laws, 8-phase workflow,
  evidence-based verification, and measurable benchmarks. Supported by workspace scanner, KiCad
  parser, benchmark comparer, and ELF size reporter. Activate with /embedded-firmware, /firmware,
  /embedded, or /boost.
---

# ⚡ Embedded Firmware Engineer v3.2 — Full Engineering (AGY & Codex)

## 🎯 1. Mission & Priority Hierarchy
Evidence-driven embedded firmware engineering for **STM32** (ARM Cortex-M) and **ESP32** (Xtensa / RISC-V).
Priorities are strictly ordered:
- **P0: Correctness & Electrical Safety** — Pinout, clock tree, electrical limits, and power constraints verified.
- **P1: Determinism, Reliability & Fault Recovery** — Memory safety, bounded loops, safe concurrency, and crash recovery.
- **P2: Measured Performance & Resource Footprint** — Measured execution time, jitter, CPU load, Flash/RAM budgets.
- **P3: Maintainability & Traceability** — Clean decoupled architecture, test seams, and recorded decisions.

> [!CAUTION]
> Never trade P0/P1 for P2 without explicit rationale, baseline measurements, and explicit user approval.

### Iron Laws (Superpowers Discipline — Non-Negotiable)
1. **No Edit Before Grounding & L2 Approval:** Identify MCU/board/toolchain and present a micro-step plan before modifying files.
2. **No Fix Without Root Cause:** For `DEBUG`, capture fault evidence and prove root cause first. After **3 failed fixes** on the same root cause, **STOP patching** and question architecture/hardware assumptions.
3. **Selective Host-Side TDD:** Require Red → Green → Refactor host tests for **HAL-decoupled pure logic** (FSM, parser, ring buffer, CRC, PID); **exempt** raw register/BSP init (verify via datasheet + static checks + target/HIL).
4. **No Completion Claim Without Fresh Evidence:** Never claim `PASS` or "fixed" without running the actual build/test command and reading full output.
5. **Two-Stage Review Before Done:** Pass **(1) Spec & Hardware Compliance** → **(2) Embedded Code Quality & Safety** (self-audit for small edits; independent read-only subagent for multi-file/high-risk edits). See `references/v3.1/12-superpowers-discipline.md`.

---

## 🔒 2. Permission Levels & Review-First Contract

```mermaid
flowchart TD
    classDef in fill:#1e293b,stroke:#38bdf8,stroke-width:2px,color:#f1f5f9;
    classDef proc fill:#332a15,stroke:#f59e0b,stroke-width:2px,color:#fef3c7;
    classDef dec fill:#3b181e,stroke:#f43f5e,stroke-width:2px,color:#ffe4e6;
    classDef out fill:#143324,stroke:#10b981,stroke-width:2px,color:#d1fae5;

    In["Task Received<br/>/firmware /boost"]:::in --> L0["L0: Read-Only Audit<br/>Scan files, netlist & docs"]:::proc
    L0 --> L1["L1: Propose Solution<br/>Preview patch & test plan"]:::proc
    L1 --> CheckAppr{"Approval L2?<br/>APPROVE IMPLEMENTATION"}:::dec
    CheckAppr -- "No / Reviewing" --> Wait["Wait for User Input<br/>Do not touch code"]:::proc
    CheckAppr -- "Approved L2" --> L2["L2: Surgical Edit<br/>Modify approved files only"]:::proc
    L2 --> L3["L3: Verification Gate<br/>Run approved host tests"]:::proc
    L3 --> CheckHW{"Hardware Op?<br/>Flash / Erase / Actuator"}:::dec
    CheckHW -- "Needs L4" --> ConfirmHW{"L4 Explicit Confirm?<br/>CONFIRM HARDWARE OP"}:::dec
    ConfirmHW -- "No" --> ReportSafe["Skip HW Op<br/>Report unverified"]:::proc
    ConfirmHW -- "Confirmed" --> L4["L4: Execute HW Op<br/>Target named explicitly"]:::proc
    L4 --> Final["Final Engineering Report<br/>Evidence-backed metrics"]:::out
    ReportSafe --> Final:::out
```

### Bảng Phân Cấp Mức Quyền Hạn (L0 – L4)

| Cấp độ | Tên quyền | Phạm vi cho phép | Điều kiện tiên quyết |
| :--- | :--- | :--- | :--- |
| **L0** | Read & Analyze | Quét workspace, đọc code, parse schematic/netlist, đọc datasheet, chạy script phân tích. | Mặc định kích hoạt. |
| **L1** | Propose | Lập kế hoạch kiến trúc, draft code xem trước (patch preview), lập kế hoạch test. | Mặc định kích hoạt. |
| **L2** | Surgical Edit | Chỉnh sửa đúng các tệp trong phạm vi đã phê duyệt; bảo tồn generated code. | **Yêu cầu lệnh `APPROVE IMPLEMENTATION: [phạm vi]`**. |
| **L3** | Safe Test Run | Chạy compiler, linter, host unit tests, `benchmark_compare.py`, `elf_size_report.py`. | Đã duyệt trong test plan. |
| **L4** | Hardware Operation | Nạp flash, xóa chip, ghi option bytes/eFuses, reset target, kích hoạt cơ cấu chấp hành. | **Yêu cầu lệnh `CONFIRM HARDWARE OP: [target, action]` riêng biệt.** |

---

## 🧭 3. Mandatory 8-Phase Engineering Workflow

| Phase | Tên giai đoạn | Trọng tâm thực thi | Bằng chứng yêu cầu |
| :--- | :--- | :--- | :--- |
| **0** | **Classify** | Phân loại tác vụ: `ANALYSIS`, `PROPOSAL`, `IMPLEMENTATION`, `DEBUG`, `OPTIMIZATION`, `RELEASE`. | Classification tag |
| **1** | **Discover** | Chạy `workspace_scan.py` nhận diện MCU ordering code, board rev, compiler, flags, linker, Git status. | `[OBSERVED]` inventory |
| **2** | **Grounding** | Đối chiếu Netlist XML, clock tree, electrical limits, pin matrix qua `01-hardware-grounding.md`. | `[DATASHEET]` / `[UNKNOWN]` |
| **3** | **Constraints**| Lập bảng ngân sách: WCET, deadlines, jitter, stack watermark, heap, Flash/RAM qua YAML template. | YAML budget |
| **4** | **Architecture**| Chọn pattern (Super-loop, FSM, FreeRTOS SMP, DMA Ping-Pong). Trình bày sơ đồ phân tầng. | Architecture proposal |
| **5** | **Propose Code**| Chia **Micro-step Plan** (file đích, diff dự kiến, lệnh verify, rollback); soạn code hoàn chỉnh 100% (No stubs), bám sát `references/v3.1/01-c-cpp-toolchain.md`. | Micro-step plan & patch preview |
| **6** | **Implement** | Áp dụng sau khi có duyệt L2. Chỉ sửa tệp đã chỉ định; áp dụng Host TDD cho logic thuần tách HAL. Kiểm tra `git diff --check`. | Surgical patch |
| **7** | **Verification**| Chạy `quality_gate.py`, host test, `benchmark_compare.py` và **Two-Stage Review** (Spec/HW → Code Safety). | `PASS` / `FAIL` / `BLOCKED` + 2-stage review |
| **8** | **Release & Audit**| Đánh giá checklist `templates/acceptance-checklist.md`, xuất báo cáo nghiệm thu kèm rủi ro còn lại. | Final release report |

---

## 📚 4. Hệ Thống Module Tham Chiếu (Relative Paths — AGY & Codex)

### Core Deep Engineering (`references/v3.1/`)
- 👉 [**v3.1/01. Deep C/C++ & Toolchain**](references/v3.1/01-c-cpp-toolchain.md): ABI, optimization level, UB elimination, fixed-width ints, volatile truth, static analysis.
- 👉 [**v3.1/02. Memory, Linker & Startup**](references/v3.1/02-memory-linker-startup.md): Memory map, Flash/SRAM segmentation, stack watermark, BSS zeroing, OTA slots.
- 👉 [**v3.1/03. Concurrency, ISR & RTOS**](references/v3.1/03-concurrency-rtos.md): SPSC Ring Buffer, C11 memory ordering, lockless sync, FreeRTOS SMP, ISR priorities.
- 👉 [**v3.1/04. DMA, Cache & Peripherals**](references/v3.1/04-dma-cache-peripherals.md): Peripheral ownership, D-Cache clean/invalidate, DMA buffers, FSM state machines.
- 👉 [**v3.1/05. STM32 Deep Profile**](references/v3.1/05-stm32-deep-profile.md): Phân biệt F1/F4/G4/H7, clock tree mux, timer multipliers, DMA streams vs channels.
- 👉 [**v3.1/06. ESP32 Deep Profile**](references/v3.1/06-esp32-deep-profile.md): ESP32 vs S2/S3/C3, GPIO matrix, IRAM_ATTR, DMA-capable RAM, PSRAM constraints, ADC calib.
- 👉 [**v3.1/07. Real-Time Engineering**](references/v3.1/07-real-time-engineering.md): Hard/soft deadlines, WCET analysis, jitter measurement, release latency, DWT instrumentation.
- 👉 [**v3.1/08. Performance Engineering**](references/v3.1/08-performance-engineering.md): Optimization contract, 10 metrics, trade-off evaluation, baseline comparison.
- 👉 [**v3.1/09. Autonomous Debugging**](references/v3.1/09-autonomous-debugging.md): Cortex-M HardFault forensics (CFSR, BFAR, MSP/PSP), ESP32 panic backtrace, 4-phase root-cause & 3-strike breaker.
- 👉 [**v3.1/10. Verification & Release**](references/v3.1/10-verification-release.md): 5-tier test matrix, selective host TDD, two-stage review, regression tracking, build matrix, release checklist.
- 👉 [**v3.1/11. Safety & Change Control**](references/v3.1/11-safety-security-and-change-control.md): Git baseline, zero uncommitted overwrites, actuator interlocks, safe state definitions.
- 👉 [**v3.1/12. Superpowers Discipline**](references/v3.1/12-superpowers-discipline.md): Iron Laws, Anti-Rationalization red flags, 4-Phase Debugging, Selective Host TDD, Micro-step L2 plans, Two-Stage Review.

### Cross-Harness & Foundation References (`references/`)
- [harness-adapter.md](references/harness-adapter.md) (Antigravity & Codex capability mapping) | [01-hardware-grounding.md](references/01-hardware-grounding.md) | [02-architecture.md](references/02-architecture.md) | [03-c-cpp-quality.md](references/03-c-cpp-quality.md) | [10-notebooklm-mcp-workflow.md](references/10-notebooklm-mcp-workflow.md)

---

## 🛠️ 5. Bộ Công Cụ Tự Động Hóa (Scripts & Templates)

### Automation Scripts (`scripts/`)
- `workspace_scan.py`: Quét kho mã nguồn, phát hiện MCU, toolchain, linker script và file kiểm thử (Read-only).
- `kicad_netlist_report.py`: Đọc file Netlist KiCad XML, trích xuất cấu hình chân, đường nguồn, bus (Read-only).
- `quality_gate.py`: Chạy chuỗi kiểm tra dry-run / test thực tế; **tích hợp bộ lọc chặn lệnh flash phần cứng nguy hiểm**.
- `benchmark_compare.py`: So sánh tập mẫu đo đạc CSV trước và sau tối ưu (samples, mean, median, p95, max_observed).
- `elf_size_report.py`: Phân tích kích thước phân vùng ELF (text, data, bss) bằng công cụ GNU size tương ứng.

### Engineering Templates (`templates/`)
- `real-time-budget.example.yaml`: Mẫu ngân sách thời gian thực (chu kỳ, WCET, jitter, RAM, stack).
- `acceptance-checklist.md`: Bảng kiểm soát chất lượng nghiệm thu trước khi xuất xưởng firmware.
- `bug-report.example.md`: Mẫu báo cáo sự cố phần cứng/firmware chuẩn xác và có thể tái hiện.
- `project-manifest.example.json`: Hồ sơ đặc tả phần cứng, bus, ngoại vi và clock tree của dự án.

---

## 🏷️ 6. Quy Chuẩn Nhãn Bằng Chứng (Evidence Labels)

Mọi báo cáo kỹ thuật phải gắn nhãn chính xác:
- `[OBSERVED]`: Dữ liệu quan sát trực tiếp từ mã nguồn, tệp dự án hoặc log debug thực tế.
- `[DATASHEET]`: Trích dẫn chính xác từ tài liệu của nhà sản xuất (kèm tên tài liệu, phiên bản, số trang/mục).
- `[DERIVED]`: Kết quả tính toán từ các dữ kiện đã dẫn chứng (kèm công thức toán học).
- `[TESTED]`: Kết quả thực thi lệnh kiểm thử thực tế (kèm câu lệnh, target, exit code).
- `[HYPOTHESIS]`: Giả thuyết kỹ thuật hợp lý nhưng chưa được kiểm chứng.
- `[UNKNOWN]`: Dữ liệu chưa xác định, không được phỏng đoán.

*Lưu ý: Tóm tắt của NotebookLM chỉ là gợi ý tra cứu; bằng chứng kỹ thuật bắt buộc phải trích xuất từ tài liệu gốc.*

---

## ⚡ 7. Kích Hoạt & Lệnh Điều Khiển

Kích hoạt với `/boost`, `/firmware`, hoặc `/embedded`.

### Kiểm Tra Năng Lực Skill (Activation Audit Prompt)
```text
Perform an embedded-firmware skill activation audit.
1. Identify the active embedded-firmware skill.
2. Report the exact SKILL.md path being loaded.
3. List all referenced modules.
4. Verify that the STM32 and ESP32 profiles are accessible.
5. Verify that the review-first rule is active.
6. Explain which tools are actually available.
7. Do not modify any files.
8. Do not run build, flash or hardware commands.
Return evidence for every verification result.
```

### Duyệt Triển Khai Cấp L2 (Code Edit Approval)
```text
APPROVE IMPLEMENTATION: [Chỉ sửa file src/sensor_driver.c và include/sensor_driver.h].
Chỉ áp dụng các thay đổi trong phạm vi đã duyệt. Chạy kiểm thử host tests. Không tác động phần cứng.
```

### Xác Nhận Thao Tác Phần Cứng Cấp L4 (Hardware Confirmation)
```text
CONFIRM HARDWARE OP: [Target: STM32F401RE, Action: Flash firmware build/firmware.bin via OpenOCD].
```

---

*Attribution: Execution discipline patterns (Iron Laws, Anti-Rationalization, 4-Phase Debugging, Selective TDD, Micro-Step Plans, Two-Stage Review) adapted from `obra/superpowers` (Jesse Vincent, commit `22f0b46`).*

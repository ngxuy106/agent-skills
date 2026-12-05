# Cross-Harness Adapter (Antigravity & Codex)

This skill is authored as a single source of truth shared between **Google Antigravity** and **OpenAI Codex**. Always resolve all referenced files (`references/...`, `scripts/...`, `templates/...`) **relative to this skill's root directory**, never via hardcoded IDE paths.

---

## 1. Instruction Priority

1. Host platform safety policies and sandbox boundaries.
2. Direct user instructions in the current turn.
3. Workspace project rules (`AGENTS.md`, `CLAUDE.md`, `.agents/rules/`).
4. This `embedded-firmware` skill and its `references/`.

---

## 2. Capability Mapping

| Workflow Action | Google Antigravity | OpenAI Codex |
| :--- | :--- | :--- |
| **Skill root** | `~/.gemini/config/skills/embedded-firmware/` | `~/.codex/skills/embedded-firmware/` (linked to AGY source) |
| **File read / search** | `read_file`, search tools | Native file read / shell inspection |
| **Read-only scripts (L0/L3)** | `run_command` (`python scripts/...`) | Shell tool (`python scripts/...`) |
| **Surgical edits (L2)** | `edit_file` / `write_file` (after `APPROVE IMPLEMENTATION`) | `apply_patch` / file edit (after `APPROVE IMPLEMENTATION`) |
| **Independent Review (Stage 1/2)** | `invoke_subagent` (`research` or `egm-codebase-details`) for multi-file/high-risk changes | Spawn read-only reviewer subagent if available; otherwise run explicit 2-stage self-audit checklist |
| **Hardware ops (L4)** | Blocked until `CONFIRM HARDWARE OP` | Blocked until `CONFIRM HARDWARE OP` |

---

## 3. Portable Invocation Notes

- Activate on `/embedded-firmware`, `/firmware`, `/embedded`, `/boost`, or embedded STM32/ESP32 engineering requests.
- Do not assume GUI-only features (such as Antigravity artifacts or plugin cards) exist when running inside Codex CLI; return concise Markdown tables, diffs, and exact command outputs directly in chat.
- Always run helper scripts with `python` (or `py -3` on Windows if `python` is absent) and report exact command + exit code + summary.

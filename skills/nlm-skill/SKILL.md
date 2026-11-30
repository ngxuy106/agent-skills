---
name: nlm-skill
description: Tương tác và tự động hóa Gemini Notebook (NotebookLM) qua MCP hoặc CLI nlm để tạo sổ tay, nạp nguồn (URL, YouTube, Drive), truy vấn giáo trình, sinh podcast, báo cáo, quiz, flashcard, slide và mindmap.
version: "0.15.6"
---

# Gemini Notebook CLI & MCP Expert

This skill provides guidance for using Gemini Notebook (NotebookLM) via both the `nlm` CLI and MCP tools.

## Tool Detection (CRITICAL - Read First!)

**ALWAYS check which tools are available before proceeding:**

1. **Check for MCP tools**: Tool names vary by host; look for `mcp__gemini-notebook-mcp__*`, `mcp__notebooklm_mcp__*`, or `mcp_gemini_notebook_mcp_*`.
2. **Follow an explicit surface choice**: If the user asks for MCP or CLI, use it.
3. **Choose by task when both are available**: Use MCP for notebook operations and downloads inside its configured download directory. Use the CLI for an explicit `--profile` without changing the MCP default account, or for a user-directed output path outside the MCP download directory. Ask only if the choice would materially change the result and the user's preference is unclear.
4. **Use the available surface** when only MCP or only CLI is callable; read its tool docstring or `nlm <command> --help` before supplying unfamiliar options.

**Decision Logic:**

```text
has_mcp_tools = check_available_tools()  # Look for any NotebookLM MCP tool name above
has_cli = check_bash_available()         # Can run nlm commands

if user_named_mcp_or_cli:
    use_that_surface()
elif needs_workspace_output_outside_mcp_root or needs_explicit_profile_without_switching_default:
    use_cli()
elif has_mcp_tools:
    use_mcp()
elif has_cli:
    use_cli()
```

Check the active account before a mutation when more than one profile is saved: `nlm login profile list` shows accounts, and `nlm config get auth.default_profile` shows the MCP default. CLI commands can use `--profile <name>`. MCP tools use the active profile: call the `profile` tool (`action=list`, then `action=switch` with `name=...`) to change it for this MCP server until it restarts (add `make_default=true` only when the user asks to change their default). While a switch is active, tool results carry `active_profile_note`; tell the user which account is in use. `usage_get(profile=...)` is an account-specific read and does not switch other MCP tools.

## Quick Reference

```bash
nlm --help              # List all commands
nlm <command> --help    # Help for specific command
nlm --ai                # Full AI-optimized documentation (RECOMMENDED)
nlm --version           # Check installed version
nlm usage               # Check rolling and weekly plan usage and reset times
nlm usage --json        # Return usage data as machine-readable JSON
```

## Critical Rules (Read First!)

1. **Authenticate when needed**: Run `nlm login` for first-time setup or confirmed stale/missing credentials. Saved cookies often remain usable for weeks.
2. **Do not confuse network failures with expired auth**: `auth_status="unverified"` means the probe was inconclusive. Check connectivity or try an API call before asking the user to log in again.
3. **Auto-Authentication Recovery**: The CLI includes automatic 3-layer auth recovery (CSRF refresh -> Token reload -> Headless Auth) and 3x server error retries. Only manually run `nlm login` if all recovery layers fail. Explicit `nlm auth refresh` bypasses per-process cooldowns; `--http-only` avoids opening a browser when unattended.
4. **ALWAYS ASK USER BEFORE DELETE**: Before executing ANY delete command, ask the user for explicit confirmation. Deletions are **irreversible**.
5. **Always obtain approval before generation or deletion**: Direct `studio_create` and delete operations enforce `--confirm` / `confirm=True`. Preserve the approval gate on batch Studio calls too.
6. **Research needs a destination**: Pass `--notebook-id <id>` for an existing notebook or `--title <title>` to create one.
7. **Capture IDs from output**: Create/start commands return IDs needed for subsequent operations.
8. **Use aliases**: Simplify long UUIDs with `nlm alias set <name> <uuid>`; run `nlm alias list` first to avoid conflicts.
9. **DO NOT launch REPL**: Never use `nlm chat start` — it opens an interactive REPL that AI tools cannot control. Use `nlm notebook query` for one-shot Q&A instead.
10. **Choose output format wisely**: Default output (no flags) is compact and token-efficient. Use `--quiet` to capture IDs for piping; use `--json` only when parsing fields programmatically.
11. **Studio: fast track by default**: Infer format/style/prompt silently—one compact line, then `studio_create(confirm=True)`. **Cinematic video is always guided** (quota-limited). See **[references/studio-prompting-guide.md](references/studio-prompting-guide.md)**.
12. **Check plan usage before quota-limited work**: Run `nlm usage` (MCP: `usage_get`) before expensive chat or Studio work when budget availability matters.

**Current MCP surface:** 53 tools (`note`, `label`, `studio_status`, `batch`, `pipeline`, `tag`, `profile`, `alias`, `source_add`, `studio_create`, `download_artifact`, `usage_get`, etc.).

## Workflow Decision Tree

```text
User wants to...
│
├─► Work with NotebookLM for the first time
│   └─► nlm login → nlm notebook create "Title"
│
├─► Add content to a notebook
│   ├─► URL / YouTube → nlm source add <nb-id> --url "https://..."
│   ├─► Pasted text   → nlm source add <nb-id> --text "content" --title "Title"
│   ├─► Google Drive  → nlm source add <nb-id> --drive <doc-id> --type doc
│   └─► Discover new  → nlm research start "query" --notebook-id <nb-id>
│
├─► Generate Studio artifacts (audio, report, quiz, flashcards, mindmap, slides, infographic, video, data-table)
│   └─► nlm <artifact> create <nb-id> --confirm   (or MCP studio_create)
│
├─► Ask questions about sources
│   └─► nlm notebook query <nb-id> "question"     (never `nlm chat start`)
│
└─► Manage / cleanup
    ├─► List notebooks / sources → nlm notebook list | nlm source list <nb-id>
    └─► Delete (after user approval) → nlm source/notebook delete <id> --confirm
```

## Command Categories & Output Formats (On-Demand)

For detailed subcommands (Authentication, Notebooks, Sources, Chat, Research, Studio Creation, Downloads, Sharing, Aliases, Config, Tags, Batch, Cross-Notebook, Pipelines) and JSON/quiet output schemas, read **[references/cli-categories-and-formats.md](file:///C:/Users/PC/.gemini/config/skills/nlm-skill/references/cli-categories-and-formats.md)** or **[references/command_reference.md](file:///C:/Users/PC/.gemini/config/skills/nlm-skill/references/command_reference.md)**.

## Common Patterns

```bash
# 1. Research → Podcast Pipeline
nlm notebook create "AI Research 2026"
nlm alias set ai <notebook-id>
nlm research start "agentic AI trends" --notebook-id ai --mode deep
nlm research status ai --max-wait 900
nlm research import ai <task-id>
nlm audio create ai --format deep_dive --confirm

# 2. Study Materials Generation
nlm report create <id> --format "Study Guide" --confirm
nlm quiz create <id> --count 10 --difficulty 3 --focus "Exam prep" --confirm
nlm flashcards create <id> --difficulty medium --focus "Core terms" --confirm

# 3. Drive Sync & Cross-Notebook Query
nlm source stale <id> && nlm source sync <id> --confirm
nlm cross query "What are the main conclusions?" --tags "ai"
```

## Error Recovery & Rate Limiting

| Error | Cause | Solution |
| :--- | :--- | :--- |
| `"Cookies have expired"` / `"authentication may have expired"` | Session timeout | `nlm login` |
| `"Notebook/Source not found"` | Invalid ID | `nlm notebook list` / `nlm source list <nb-id>` |
| `"Rate limit exceeded"` | Quota / burst limit | Check `nlm usage` / `usage_get`; wait 1–2 min or until reset |
| `"Research already in progress"` | Pending research | Use `--force` or import first |
| `"Import timed out"` | Large notebook | Use `--timeout 600` |
| `RPCDriftError` / rotated method ID | Internal RPC changed | Run with `--debug`, set `NOTEBOOKLM_RPC_OVERRIDES`, restart MCP |

- Wait ~2s between source/query/research calls; run Studio generations sequentially.

## References

- **[cli-categories-and-formats.md](file:///C:/Users/PC/.gemini/config/skills/nlm-skill/references/cli-categories-and-formats.md)**: Full CLI command categories (1–16) and output format schemas
- **[command_reference.md](file:///C:/Users/PC/.gemini/config/skills/nlm-skill/references/command_reference.md)**: Complete command signatures
- **[studio-prompting-guide.md](file:///C:/Users/PC/.gemini/config/skills/nlm-skill/references/studio-prompting-guide.md)** & **[studio-prompt-examples.md](file:///C:/Users/PC/.gemini/config/skills/nlm-skill/references/studio-prompt-examples.md)**: Studio prompt best practices & templates
- **[workflows.md](file:///C:/Users/PC/.gemini/config/skills/nlm-skill/references/workflows.md)**: End-to-end task sequences (including Workflows 15–17)
- **[troubleshooting.md](file:///C:/Users/PC/.gemini/config/skills/nlm-skill/references/troubleshooting.md)** & **[remote-mcp.md](file:///C:/Users/PC/.gemini/config/skills/nlm-skill/references/remote-mcp.md)**: Error handling & remote MCP security

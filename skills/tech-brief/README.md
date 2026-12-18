# Tech Brief (`skills/tech-brief`)

## Overview
Zero-cost, portable local aggregator, anti-hallucination validator, static self-contained HTML editorial reader, and structured Obsidian vault exporter for daily engineering news across 5 domains:
1. **Edge AI & TinyML / NPU** (`edge_ai`, priority)
2. **AI & Foundation Models** (`ai_core`)
3. **MCUs & Embedded Systems** (`embedded_mcu`)
4. **PCB Design & Hardware** (`pcb_hw`)
5. **Semiconductors & Core Architecture** (`silicon_tech`)

Built with **pure Python 3.12 standard library only** (zero `pip` dependencies, zero paid APIs, zero external LLM keys required).

## Structure
- `SKILL.md`: Portable 4-step workflow for AI coding agents (Antigravity, Claude Code, Codex, Cursor, Gemini CLI).
- `scripts/tech_brief.py`: CLI entrypoint (`fetch`, `validate`, `render`, `open`).
- `scripts/tech_brief/`:
  - `config.py`: `DOMAINS`, 42 curated open `SOURCES`, per-source anti-spam cap (`MAX_ITEMS_PER_SOURCE = 3`), env-configurable `DATA_DIR` (`TECH_BRIEF_DATA_DIR`) and `DEFAULT_OBSIDIAN_DIR` (`TECH_BRIEF_OBSIDIAN_DIR`).
  - `fetcher.py`: Per-host queued parallel fetcher with `ETag`/`Last-Modified` cache, RSS/Atom/HN Algolia/HF Daily Papers parsers, and RSS thumbnail extraction.
  - `processor.py`: URL canonicalization, version-preserving title deduplication, domain keyword refinement, per-domain quota selection, 25 KB payload cap, and 14-day `seen_index.json`.
  - `validator.py`: Strict schema + verbatim URL anti-hallucination validator + same-day `revision` auto-increment.
  - `renderer.py` & `template.py`: Self-contained HTML editorial reader (`Lora Variable` + `Manrope Variable` Vietnamese WOFF2 fonts, Lucide SVG sprite, Technical Blueprint SVG fallbacks, Light/Dark Mode, read tracking, bookmarks, compact mode, keyboard shortcuts).
  - `obsidian_sync.py`: Auto-maintains Obsidian MOC, Obsidian Bases (`.base`), `01 - Nhật ký theo ngày/YYYY/YYYY-MM/`, and 5 topic rollups under `02 - Lưu trữ theo Chuyên mục/` with `auto_generated: true` overwrite guard.
  - `open_brief.bat`: Windows 1-click launcher.
- `tests/test_tech_brief.py`: Unit tests verifying core invariants.
- `references/design.md`: Full EGM architectural design document.

## Quick Start
```bash
# 1. Fetch open feeds and build compact raw_candidates.json (<= 25 KB)
python skills/tech-brief/scripts/tech_brief.py fetch

# 2. (With AI agent using SKILL.md) Synthesize .workspace/tech_brief/brief_YYYY-MM-DD.json
#    Or render raw fallback immediately without AI:
python skills/tech-brief/scripts/tech_brief.py fetch --render-raw

# 3. Validate, render self-contained HTML + Obsidian archive, and open
python skills/tech-brief/scripts/tech_brief.py validate .workspace/tech_brief/brief_YYYY-MM-DD.json
python skills/tech-brief/scripts/tech_brief.py render --date YYYY-MM-DD --obsidian --obsidian-dir "/path/to/Vault/Tech Briefs"
python skills/tech-brief/scripts/tech_brief.py open
```

## Environment Variables (Optional)
- `TECH_BRIEF_DATA_DIR`: Override output/cache directory (default: `<cwd>/.workspace/tech_brief`).
- `TECH_BRIEF_OBSIDIAN_DIR`: Default Obsidian destination when `--obsidian` is passed without `--obsidian-dir`.

## Invariants (For Contributors & AI Agents)
- Keep Python 3.12 standard library only — do not add third-party `pip` dependencies.
- Keep `raw_candidates.json` `<= 25000` bytes (`MAX_PAYLOAD_BYTES`) and `<= 40` items (`MAX_TOTAL_CANDIDATES`).
- `validate_brief()` must reject non-`http`/`https` URLs, invalid `domain` IDs, and any `url` not present verbatim in `raw_candidates.json`.
- `render_html()` must escape `</` as `<\/` in embedded JSON and render data via DOM `textContent` only (no `innerHTML` on untrusted data).
- `export_obsidian_markdown()` must refuse to overwrite any existing `.md` note lacking `auto_generated: true` in YAML frontmatter.
- All JSON and HTML writes must remain atomic (`temp` + `os.replace()`).

## Verification
```bash
python -m unittest discover -s skills/tech-brief/tests -p "test_tech_brief.py" -v
```

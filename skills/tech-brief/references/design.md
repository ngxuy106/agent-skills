# Local Tech & Edge AI Daily Meta Brief (`tech-brief`)

*   **Author:** `ngxuy106`
*   **Status:** Approved
*   **Date:** 2026-12-16

--------------------------------------------------------------------------------

## Overview

`tech-brief` is a zero-cost, single-user Windows tool that aggregates daily engineering updates from open RSS/Atom feeds and public APIs, filters them locally in Python, uses Antigravity (`/tech-brief` skill) to synthesize Vietnamese meta-trends and technical takeaways, and renders self-contained static HTML plus optional Obsidian Markdown notes.

## The Problem

Tracking Edge AI, AI model engineering, MCUs/embedded systems, PCB design, and semiconductors across 20+ primary blogs, release feeds, papers, and forums produces hundreds of daily items with cross-posted duplicates and high noise. Standard RSS readers do not synthesize cross-source trends in Vietnamese, while external LLM APIs or local LLMs violate the user's zero-cost and hardware constraints (no external API keys, no local LLM).

## Goals

*   Collect and filter 20–26 open RSS/Atom/JSON sources across 5 domains with priority on `edge_ai` using Python 3.12 stdlib only (zero pip dependencies).
*   Keep `raw_candidates.json` <= 25 KB (~40 items max, summaries <= 420 chars) so `/tech-brief` consumes bounded Antigravity context.
*   Enforce deterministic post-synthesis validation so `brief_YYYY-MM-DD.json` matches `schema_version: 1` and contains only verbatim URLs from `raw_candidates.json`.
*   Render self-contained static HTML (`doc_tin.html`, `brief_YYYY-MM-DD.html`) viewable over `file://` in <1s with XSS-safe DOM rendering and optional non-destructive export to `<OBSIDIAN_VAULT>/Tech Briefs/` (via `--obsidian-dir` or `TECH_BRIEF_OBSIDIAN_DIR`).

## Non-Goals

*   Running a local HTTP server or reusing port `8787` (`projects/ahapilot`).
*   Scraping paywalled sites, X (Twitter), or Cloudflare-gated pages with headless browsers.
*   Calling external paid/free LLM APIs or local Ollama models.
*   Modifying `projects/README.md` or `projects/ahapilot/`.

## Open Questions

None. All architectural decisions are locked.

## Critical User Journeys (CUJs)

### CUJ 1: Daily AI Meta Brief via `/tech-brief`
*   **Given**: Windows machine with Python 3.12 and internet access.
*   **When**: User invokes `/tech-brief` in Antigravity (1–2 times/day).
*   **Then**: `tools/tech_brief.py fetch` writes `raw_candidates.json` and `source_health.json`; Antigravity synthesizes `brief_YYYY-MM-DD.json`; `validate` verifies schema and URLs; `render --obsidian` writes self-contained HTML and Obsidian Markdown; `open` launches `index.html`.

### CUJ 2: Offline / Instant Re-read via 1-Click `.bat`
*   **Given**: At least one rendered `index.html` exists in `.workspace/tech_brief/`.
*   **When**: User double-clicks `tools/tech_brief/open_brief.bat`.
*   **Then**: The latest brief opens in the default browser over `file://` in <1s, with date history links, 5-domain filters, keyword search, and Source Health drawer.

### CUJ 3: Raw Fallback Without AI Synthesis
*   **Given**: User wants raw headlines without running `/tech-brief`.
*   **When**: User runs `python tools/tech_brief.py fetch --render-raw`.
*   **Then**: `index.html` renders a clear banner distinguishing un-synthesized English RSS items from Vietnamese AI briefs and instructs running `/tech-brief`.

## Technical Plan (Architecture)

```text
[Open RSS/Atom/HN/HF APIs]
          │ (per-host sequential queues + ETag/Last-Modified)
          ▼
[Tier 1: fetcher.py + processor.py] ──► .workspace/tech_brief/source_health.json
          │                             .workspace/tech_brief/seen_index.json (14d TTL)
          ▼
.workspace/tech_brief/raw_candidates.json (<= 25 KB, <= 40 items)
          │
          ▼
[Tier 2: Antigravity /tech-brief Skill] ──► .workspace/tech_brief/brief_YYYY-MM-DD.json
          │
          ▼
[validator.py] (schema_version=1, domain enum, verbatim URL check)
          │
          ├──► [renderer.py -> HTML] ──► .workspace/tech_brief/brief_YYYY-MM-DD.html + doc_tin.html
          └──► [renderer.py -> MD]   ──► <OBSIDIAN_VAULT>/Tech Briefs/ (MOC, .base, YYYY/YYYY-MM/, Topics)
```

### Data Contracts (`schema_version: 1`)

*   **`raw_candidates.json`**: `{ schema_version, run_id, generated_at, funnel: { total_fetched, after_time_filter, after_dedup, final_candidates, payload_bytes }, items: [{ id, title, url, canonical_url, discussion_url, source_id, source, domain, tier, published_at, summary, cross_source_count, also_seen_on, score, score_breakdown }] }`
*   **`source_health.json`**: `{ schema_version, run_id, generated_at, summary: { total, ok, not_modified, failed }, sources: [{ source_id, name, domain, status, http_status, latency_ms, items_fetched, error_type, error_message }] }`
*   **`brief_YYYY-MM-DD.json`**: `{ schema_version, date, revision, generated_at, meta_trends: [{ title, summary, domains, signal_level }], items: [{ id, title, url, discussion_url, source, domain, published_at, summary_vi, why_it_matters_vi, tags }] }`

## Alternatives Considered

### Alternative A: Off-the-Shelf RSS Readers + Newsletters
*   **Pros**: Zero custom code.
*   **Cons**: No cross-source Vietnamese meta-trend synthesis tailored to Edge AI + Embedded + PCB.
*   **Reason for Rejection**: Rejected by author: does not solve reading overload or cross-source synthesis.

### Alternative B: External LLM API Keys or Local LLM (Ollama)
*   **Pros**: Fully automated unattended summarization.
*   **Cons**: External keys risk billing/quotas; user's machine has no local LLM.
*   **Reason for Rejection**: Rejected by author: violates zero-cost and hardware constraints.

### Alternative C: Local Python HTTP Server + Web App (`127.0.0.1`)
*   **Pros**: Supports in-browser "Quick Raw Refresh" button.
*   **Cons**: Port management, orphaned Windows processes, CORS/CSRF surface, and dual-refresh UX confusion.
*   **Reason for Rejection**: Rejected by author: static self-contained HTML (`file://`) + Obsidian Markdown provides simpler maintenance and zero server lifecycle.

### Alternative D: Obsidian-Only Output (No HTML Viewer)
*   **Pros**: Minimal code.
*   **Cons**: Requires Obsidian desktop app to read; loses dedicated 5-domain filter bar and Source Health diagnostics table.
*   **Reason for Rejection**: Rejected in favor of generating both static HTML and optional Obsidian Markdown from one canonical JSON.

## Non-Functional Requirements

*   **Security & XSS**: Rendered HTML embeds JSON in `<script type="application/json">` with `</` escaped as `<\/`. JS builds DOM exclusively via `document.createElement` and `textContent` (no `innerHTML` on data) and accepts only `http://` / `https://` URLs.
*   **Token & Storage**: `raw_candidates.json` capped at <= 25,000 bytes. All runtime artifacts live under gitignored `.workspace/tech_brief/`.
*   **Windows UTF-8 & Atomicity**: `PYTHONUTF8=1`, `encoding="utf-8"`, `ensure_ascii=False`, atomic writes via temp file + `os.replace()`.
*   **Obsidian Safety**: Export refuses to overwrite any existing `.md` note that lacks `auto_generated: true` in YAML frontmatter.

## Detailed Implementation Plan

### Target Files to Create/Modify

1.  `tools/tech_brief/__init__.py` (Create): Package version and `SCHEMA_VERSION = 1`.
2.  `tools/tech_brief/config.py` (Create): UTF-8 console helper, paths, 5-domain taxonomy (`DOMAINS`), payload limits, and curated `SOURCES`.
3.  `tools/tech_brief/fetcher.py` (Create): Per-host queued HTTP fetcher with `ETag`/`Last-Modified`, RSS/Atom/HN/HF parsers, and `source_health` telemetry.
4.  `tools/tech_brief/processor.py` (Create): URL canonicalization, version-preserving title deduplication, domain keyword refinement, quota selection, 25 KB cap, atomic JSON writes.
5.  `tools/tech_brief/validator.py` (Create): Strict schema, domain enum, URL protocol, and verbatim `raw_candidates.json` URL validation + same-day revision writer.
6.  `tools/tech_brief/renderer.py` (Create): Self-contained `uidesign`-compliant HTML renderer (`brief_YYYY-MM-DD.html`, `index.html`) and safe Obsidian Markdown exporter.
7.  `tools/tech_brief/cli.py` & `tools/tech_brief.py` (Create): CLI entrypoint (`fetch`, `validate`, `render`, `open`).
8.  `tools/tech_brief/open_brief.bat` (Create): Windows 1-click launcher with quoted paths and log-on-error pause.
9.  `tools/test_tech_brief.py` (Create): Unit tests for URL canonicalization, dedup, parsers, quotas/cap, validator, XSS escaping, and Obsidian export guard.
10. `.agents/skills/tech-brief/SKILL.md` (Create): Antigravity skill workflow for `/tech-brief`.
11. `tools/tech_brief/README.md` & `tools/README.md` (Create / Modify): EGM component contract and tools index entry.

### Verification Plan

*   **Unit Tests**: `python -m unittest discover -s tools -p "test_tech_brief.py" -v`
*   **Live Fetch & Validation**: `python tools/tech_brief.py fetch`, inspect `source_health.json` and `raw_candidates.json` (<= 25 KB), generate `brief_2026-12-16.json`, run `validate` and `render --obsidian`.

--------------------------------------------------------------------------------

*Drafted with EGM*

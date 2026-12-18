"""CLI interface for Local Tech & Edge AI Daily Meta Brief."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from .config import (
    DATA_DIR,
    DEFAULT_OBSIDIAN_DIR,
    HTTP_CACHE_PATH,
    RAW_CANDIDATES_PATH,
    SEEN_INDEX_PATH,
    SOURCE_HEALTH_PATH,
    SOURCES,
    configure_utf8_console,
)
from .fetcher import fetch_all_sources
from .processor import atomic_write_json, build_candidates, load_json_safe
from .renderer import export_obsidian_markdown, render_html
from .validator import save_validated_brief


def cmd_fetch(args: argparse.Namespace) -> int:
    http_cache = load_json_safe(HTTP_CACHE_PATH, {})
    seen_index = load_json_safe(SEEN_INDEX_PATH, {})
    raw_items, source_health, updated_cache = fetch_all_sources(SOURCES, http_cache)
    candidates, health, updated_seen = build_candidates(
        raw_items,
        source_health,
        seen_index,
        max_age_days=args.max_age_days,
    )
    atomic_write_json(RAW_CANDIDATES_PATH, candidates)
    atomic_write_json(SOURCE_HEALTH_PATH, health)
    atomic_write_json(HTTP_CACHE_PATH, updated_cache)
    atomic_write_json(SEEN_INDEX_PATH, updated_seen)

    s = health["summary"]
    f = candidates["funnel"]
    print(
        f"Fetch complete: {s['ok']} ok, {s['not_modified']} 304, {s['failed']} failed / {s['total']} sources | "
        f"Candidates: {f['final_candidates']} ({f['payload_bytes']} bytes) -> {RAW_CANDIDATES_PATH}"
    )
    if args.render_raw:
        dated, idx = render_html(raw_fallback=True)
        print(f"Rendered raw fallback HTML: {idx} ({dated.name})")
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    brief_path = Path(args.brief_json)
    brief_data = load_json_safe(brief_path, None)
    if brief_data is None:
        print(f"ERROR: Cannot read JSON from {brief_path}", file=sys.stderr)
        return 1
    raw_path = Path(args.raw) if args.raw else RAW_CANDIDATES_PATH
    saved_path, rev = save_validated_brief(brief_data, raw_candidates_path=raw_path, data_dir=DATA_DIR)
    print(f"Validated brief saved: {saved_path} (revision {rev})")
    return 0


def cmd_render(args: argparse.Namespace) -> int:
    dated_html, index_html = render_html(date_str=args.date, raw_fallback=args.raw_fallback, data_dir=DATA_DIR)
    print(f"Rendered HTML: {dated_html} and {index_html}")
    if args.obsidian and not args.raw_fallback:
        target_date = args.date or dated_html.stem.replace("brief_", "")
        brief_data = load_json_safe(DATA_DIR / f"brief_{target_date}.json", None)
        if brief_data is None:
            print(f"ERROR: No brief JSON found for {target_date} to export.", file=sys.stderr)
            return 1
        obs_dir = Path(args.obsidian_dir) if args.obsidian_dir else DEFAULT_OBSIDIAN_DIR
        md_path = export_obsidian_markdown(brief_data, obsidian_dir=obs_dir)
        print(f"Exported Obsidian Markdown: {md_path}")
    return 0


def cmd_open(args: argparse.Namespace) -> int:
    target = DATA_DIR / (f"brief_{args.date}.html" if args.date else "doc_tin.html")
    if not target.exists():
        print(f"No cached HTML at {target}. Running fetch --render-raw...")
        cmd_fetch(argparse.Namespace(max_age_days=7, render_raw=True))
    if hasattr(os, "startfile"):
        os.startfile(str(target))
    print(f"Opened: {target}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="tech_brief", description="Local Tech & Edge AI Daily Meta Brief CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    p_fetch = sub.add_parser("fetch", help="Fetch RSS/Atom/APIs and build raw_candidates.json")
    p_fetch.add_argument("--max-age-days", type=int, default=7)
    p_fetch.add_argument("--render-raw", action="store_true")
    p_fetch.set_defaults(func=cmd_fetch)

    p_val = sub.add_parser("validate", help="Validate brief JSON against schema and raw_candidates.json")
    p_val.add_argument("brief_json", help="Path to brief_YYYY-MM-DD.json")
    p_val.add_argument("--raw", default="", help="Optional path to raw_candidates.json")
    p_val.set_defaults(func=cmd_validate)

    p_ren = sub.add_parser("render", help="Render static self-contained HTML and optional Obsidian note")
    p_ren.add_argument("--date", default="", help="Brief date YYYY-MM-DD (defaults to latest)")
    p_ren.add_argument("--raw-fallback", action="store_true")
    p_ren.add_argument("--obsidian", action="store_true")
    p_ren.add_argument("--obsidian-dir", default="")
    p_ren.set_defaults(func=cmd_render)

    p_open = sub.add_parser("open", help="Open latest or dated HTML brief in default browser")
    p_open.add_argument("--date", default="")
    p_open.set_defaults(func=cmd_open)
    return parser


def main(argv: list[str] | None = None) -> int:
    configure_utf8_console()
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))

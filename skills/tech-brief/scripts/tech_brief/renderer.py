"""Self-contained static HTML renderer and safe Obsidian Markdown exporter."""

from __future__ import annotations

import json
import os
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from . import SCHEMA_VERSION
from .config import (
    DATA_DIR,
    DEFAULT_OBSIDIAN_DIR,
    DOMAINS,
    RAW_CANDIDATES_PATH,
    SOURCE_HEALTH_PATH,
)
from .obsidian_sync import sync_obsidian_archive
from .processor import load_json_safe
from .template import HTML_TEMPLATE

_BRIEF_FILE_RE = re.compile(r"^brief_(\d{4}-\d{2}-\d{2})\.json$")
_ASSETS_SRC = Path(__file__).resolve().parent / "assets"
_SVG_INNER_RE = re.compile(r"<svg[^>]*>(.*)</svg>", re.S)


def _sync_font_assets(data_dir: Path) -> None:
    """Copy bundled Lora and Manrope font assets alongside rendered HTML for offline file:// use."""
    for sub in ("lora", "manrope"):
        src = _ASSETS_SRC / sub
        if not src.exists():
            continue
        dst = data_dir / "assets" / sub
        dst.mkdir(parents=True, exist_ok=True)
        for item in src.iterdir():
            if item.is_file():
                target = dst / item.name
                if not target.exists() or target.stat().st_size != item.stat().st_size:
                    shutil.copy2(item, target)


def _build_icon_sprite() -> str:
    """Inline bundled Lucide SVG icons as a hidden <symbol> sprite using currentColor."""
    icons_dir = _ASSETS_SRC / "icons"
    if not icons_dir.exists():
        return ""
    symbols: list[str] = []
    for svg_path in sorted(icons_dir.glob("*.svg")):
        raw = svg_path.read_text(encoding="utf-8")
        m = _SVG_INNER_RE.search(raw)
        if not m:
            continue
        inner = m.group(1).strip()
        symbols.append(
            f'<symbol id="ic-{svg_path.stem}" viewBox="0 0 24 24" fill="none" '
            f'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
            f"{inner}</symbol>"
        )
    return '<svg xmlns="http://www.w3.org/2000/svg" style="display:none" aria-hidden="true">' + "".join(symbols) + "</svg>"


def _atomic_write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f"{path.name}.tmp.{os.getpid()}")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def _discover_history(data_dir: Path) -> list[dict[str, str]]:
    entries: list[dict[str, str]] = []
    if not data_dir.exists():
        return entries
    for p in data_dir.iterdir():
        m = _BRIEF_FILE_RE.match(p.name)
        if m:
            d = m.group(1)
            entries.append({"date": d, "file": f"brief_{d}.html"})
    entries.sort(key=lambda x: x["date"], reverse=True)
    return entries


def _raw_to_fallback_brief(raw_data: dict[str, Any]) -> dict[str, Any]:
    gen = str(raw_data.get("generated_at") or datetime.now(timezone.utc).isoformat())
    date_str = gen[:10]
    items = []
    for cand in raw_data.get("items", []):
        items.append({
            "id": cand.get("id", ""),
            "title": cand.get("title", ""),
            "url": cand.get("url", ""),
            "discussion_url": cand.get("discussion_url", ""),
            "image_url": cand.get("image_url", ""),
            "source": cand.get("source", ""),
            "domain": cand.get("domain", "ai_core"),
            "published_at": cand.get("published_at", ""),
            "summary_vi": cand.get("summary", ""),
            "why_it_matters_vi": "",
            "tags": cand.get("also_seen_on", []),
        })
    return {
        "schema_version": SCHEMA_VERSION,
        "date": date_str,
        "revision": 1,
        "generated_at": gen,
        "meta_trends": [],
        "items": items,
    }


def render_html(
    date_str: str | None = None,
    raw_fallback: bool = False,
    data_dir: Path = DATA_DIR,
    _sync_siblings: bool = True,
) -> tuple[Path, Path]:
    """Render self-contained brief_YYYY-MM-DD.html and update doc_tin.html."""
    history = _discover_history(data_dir)
    is_raw = raw_fallback
    brief_data: dict[str, Any] | None = None

    if not raw_fallback:
        target_date = date_str or (history[0]["date"] if history else None)
        if target_date:
            brief_data = load_json_safe(data_dir / f"brief_{target_date}.json", None)

    if brief_data is None:
        is_raw = True
        raw_data = load_json_safe(data_dir / "raw_candidates.json", None) or load_json_safe(RAW_CANDIDATES_PATH, {})
        brief_data = _raw_to_fallback_brief(raw_data if isinstance(raw_data, dict) else {})

    health_data = load_json_safe(data_dir / "source_health.json", None) or load_json_safe(SOURCE_HEALTH_PATH, {})
    payload = {
        "is_raw_fallback": is_raw,
        "domains": {k: {"label": v["label"], "priority": v["priority"]} for k, v in DOMAINS.items()},
        "brief": brief_data,
        "health": health_data,
        "history": history,
    }
    safe_json = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    html_text = (
        HTML_TEMPLATE
        .replace("__ICON_SPRITE__", _build_icon_sprite())
        .replace("__PAYLOAD_JSON__", safe_json)
    )
    _sync_font_assets(data_dir)

    render_date = str(brief_data.get("date") or datetime.now(timezone.utc).strftime("%Y-%m-%d"))
    dated_path = data_dir / f"brief_{render_date}.html"
    latest_path = data_dir / "doc_tin.html"
    _atomic_write_text(dated_path, html_text)
    if not history or render_date >= history[0]["date"]:
        _atomic_write_text(latest_path, html_text)
    elif not latest_path.exists():
        _atomic_write_text(latest_path, html_text)

    # Keep all archived dated HTML files in sync with the latest template and full history list
    if _sync_siblings and not is_raw:
        for entry in history:
            other_date = entry["date"]
            if other_date != render_date:
                render_html(date_str=other_date, raw_fallback=False, data_dir=data_dir, _sync_siblings=False)

    return dated_path, latest_path


def export_obsidian_markdown(
    brief_data: dict[str, Any],
    obsidian_dir: Path = DEFAULT_OBSIDIAN_DIR,
    data_dir: Path = DATA_DIR,
) -> Path:
    """Export brief JSON into structured Obsidian archive (daily tree, MOC, Base, topics)."""
    result = sync_obsidian_archive(brief_data, obsidian_dir=obsidian_dir, data_dir=data_dir)
    return result["daily"]

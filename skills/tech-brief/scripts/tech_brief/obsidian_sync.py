"""Structured Obsidian vault archiver for Tech Brief (MOC, Bases, daily tree, topic rollups)."""

from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Any

from .config import DATA_DIR, DEFAULT_OBSIDIAN_DIR, DOMAINS
from .processor import load_json_safe

_BRIEF_FILE_RE = re.compile(r"^brief_(\d{4}-\d{2}-\d{2})\.json$")

DOMAIN_TOPIC_FILES: dict[str, str] = {
    "edge_ai": "Edge AI & TinyML - NPU",
    "ai_core": "AI & Mô hình nền tảng",
    "embedded_mcu": "Vi điều khiển & Nhúng",
    "pcb_hw": "Thiết kế PCB & Phần cứng",
    "silicon_tech": "Bán dẫn & Kiến trúc lõi",
}

MOC_FILENAME = "00 - Trung tâm Bản tin Công nghệ (MOC).md"
BASE_FILENAME = "00 - Kho Bản tin Công nghệ.base"
DAILY_DIR_NAME = "01 - Nhật ký theo ngày"
TOPIC_DIR_NAME = "02 - Lưu trữ theo Chuyên mục"


def _atomic_write_guarded(path: Path, text: str) -> None:
    """Write UTF-8 file atomically, refusing to overwrite manual notes lacking auto_generated: true."""
    if path.exists():
        head = path.read_text(encoding="utf-8")[:500]
        if "auto_generated: true" not in head and "# auto_generated: true" not in head:
            raise RuntimeError(f"Refusing to overwrite manual Obsidian file without auto_generated: true: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f"{path.name}.tmp.{os.getpid()}")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def _yaml_quote(value: str) -> str:
    escaped = value.replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ").strip()
    return f'"{escaped}"'


def _load_all_briefs(data_dir: Path, current_brief: dict[str, Any]) -> list[dict[str, Any]]:
    by_date: dict[str, dict[str, Any]] = {}
    if data_dir.exists():
        for p in data_dir.iterdir():
            if _BRIEF_FILE_RE.match(p.name):
                loaded = load_json_safe(p, None)
                if isinstance(loaded, dict) and loaded.get("date"):
                    by_date[str(loaded["date"])] = loaded
    if current_brief.get("date"):
        by_date[str(current_brief["date"])] = current_brief
    return [by_date[d] for d in sorted(by_date.keys(), reverse=True)]


def _write_daily_note(brief_data: dict[str, Any], obsidian_dir: Path) -> Path:
    date_str = str(brief_data["date"])
    year, month = date_str[:4], date_str[:7]
    target = obsidian_dir / DAILY_DIR_NAME / year / month / f"{date_str} - Tech Brief.md"

    items = brief_data.get("items", [])
    trends = brief_data.get("meta_trends", [])
    top_trend = trends[0]["title"] if trends else "Cập nhật công nghệ hằng ngày"
    edge_count = sum(1 for it in items if it.get("domain") == "edge_ai")
    present_domains = sorted({it.get("domain", "") for it in items if it.get("domain") in DOMAINS})
    rev = int(brief_data.get("revision", 1))

    lines = [
        "---",
        f"title: {_yaml_quote(f'Tech Brief {date_str}')}",
        f"date: {date_str}",
        f"month: {_yaml_quote(month)}",
        f"year: {year}",
        "type: tech-brief",
        "status: active",
        f"revision: {rev}",
        f"generated_at: {_yaml_quote(str(brief_data.get('generated_at', '')))}",
        f"item_count: {len(items)}",
        f"edge_ai_count: {edge_count}",
        f"top_trend: {_yaml_quote(top_trend)}",
        f"domains: [{', '.join(present_domains)}]",
        "tags:",
        "  - tech-brief",
        "  - daily-digest",
        *[f"  - {d.replace('_', '-')}" for d in present_domains],
        "auto_generated: true",
        "---",
        "",
        f"← Quay về: [[{MOC_FILENAME[:-3]}]] | Bảng tra cứu: [[{BASE_FILENAME}]]",
        "",
        f"# Tech Brief — {date_str} (Rev #{rev})",
        "",
        "> [!abstract] Xu thế Meta hôm nay",
    ]
    for t in trends:
        doms = ", ".join(DOMAINS.get(d, {}).get("label", d) for d in t.get("domains", []))
        lines.append(f"> - **{t['title']}** *({doms})*: {t['summary']}")

    lines.extend(["", "## Tin chọn lọc theo chuyên mục", ""])
    grouped: dict[str, list[dict[str, Any]]] = {d: [] for d in DOMAINS}
    for it in items:
        grouped.setdefault(it["domain"], []).append(it)

    for dom_id, meta in DOMAINS.items():
        dom_items = grouped.get(dom_id, [])
        if not dom_items:
            continue
        topic_note = DOMAIN_TOPIC_FILES.get(dom_id, meta["label"])
        lines.append(f"### {meta['label']} — [[{topic_note}|Xem kho chuyên mục]]")
        lines.append("")
        for it in dom_items:
            lines.append(f"- **[{it['title']}]({it['url']})** — *{it['source']}* (`{it['published_at'][:10]}`)")
            lines.append(f"  - Tóm tắt: {it['summary_vi']}")
            if it.get("why_it_matters_vi"):
                lines.append(f"  - Ý nghĩa kỹ thuật: {it['why_it_matters_vi']}")
        lines.append("")

    _atomic_write_guarded(target, "\n".join(lines))
    return target


def _write_topic_rollups(all_briefs: list[dict[str, Any]], obsidian_dir: Path) -> list[Path]:
    written: list[Path] = []
    topic_dir = obsidian_dir / TOPIC_DIR_NAME
    latest_date = str(all_briefs[0]["date"]) if all_briefs else ""

    for dom_id, meta in DOMAINS.items():
        note_stem = DOMAIN_TOPIC_FILES[dom_id]
        target = topic_dir / f"{note_stem}.md"
        by_day: list[tuple[str, list[dict[str, Any]]]] = []
        total_items = 0
        for b in all_briefs:
            matched = [it for it in b.get("items", []) if it.get("domain") == dom_id]
            if matched:
                by_day.append((str(b["date"]), matched))
                total_items += len(matched)

        label = meta["label"]
        lines = [
            "---",
            f"title: {_yaml_quote(f'Kho Tin — {label}')}",
            "type: tech-brief-topic",
            f"domain: {dom_id}",
            f"updated: {latest_date}",
            f"total_items: {total_items}",
            f"tags: [tech-brief, topic-index, {dom_id.replace('_', '-')}]",
            "auto_generated: true",
            "---",
            "",
            f"← Quay về: [[{MOC_FILENAME[:-3]}]] | Bảng tra cứu: [[{BASE_FILENAME}]]",
            "",
            f"# {meta['label']} — Dòng thời gian lưu trữ",
            "",
            f"> [!info] Tổng hợp tự động **{total_items} mục** qua **{len(by_day)} ngày** bản tin (mới nhất ở trên).",
            "",
        ]
        if not by_day:
            lines.append("_Chưa có tin nào thuộc chuyên mục này trong các lần chạy đã lưu._")
        else:
            for d_str, day_items in by_day:
                lines.append(f"## [[{d_str} - Tech Brief|{d_str}]]")
                lines.append("")
                for it in day_items:
                    lines.append(f"- **[{it['title']}]({it['url']})** *({it['source']})* — {it['summary_vi']}")
                    if it.get("why_it_matters_vi"):
                        lines.append(f"  - *Ý nghĩa kỹ thuật:* {it['why_it_matters_vi']}")
                lines.append("")

        _atomic_write_guarded(target, "\n".join(lines))
        written.append(target)
    return written


def _write_base_file(obsidian_dir: Path) -> Path:
    target = obsidian_dir / BASE_FILENAME
    content = """# auto_generated: true
filters:
  and:
    - 'type == "tech-brief"'
    - 'file.ext == "md"'

formulas:
  edge_ratio: 'if(item_count > 0, ((edge_ai_count / item_count) * 100).round(0).toString() + "%", "0%")'

properties:
  note.date:
    displayName: "Ngày"
  note.month:
    displayName: "Tháng"
  note.revision:
    displayName: "Rev"
  note.top_trend:
    displayName: "Xu thế Meta chính"
  note.item_count:
    displayName: "Tổng tin"
  note.edge_ai_count:
    displayName: "Tin Edge AI"
  formula.edge_ratio:
    displayName: "Tỷ lệ Edge AI"

views:
  - type: table
    name: "Bản tin mới nhất"
    order:
      - file.name
      - date
      - top_trend
      - item_count
      - edge_ai_count
      - formula.edge_ratio
      - revision
    sort:
      - property: date
        direction: DESC
    summaries:
      item_count: Sum
      edge_ai_count: Sum

  - type: table
    name: "Theo tháng"
    groupBy:
      property: month
      direction: DESC
    order:
      - file.name
      - date
      - top_trend
      - item_count
      - edge_ai_count
    sort:
      - property: date
        direction: DESC

  - type: cards
    name: "Thẻ Xu thế"
    order:
      - file.name
      - date
      - top_trend
      - item_count
      - edge_ai_count
    sort:
      - property: date
        direction: DESC
"""
    _atomic_write_guarded(target, content)
    return target


def _write_moc_file(all_briefs: list[dict[str, Any]], obsidian_dir: Path) -> Path:
    target = obsidian_dir / MOC_FILENAME
    latest_date = str(all_briefs[0]["date"]) if all_briefs else ""
    total_items = sum(len(b.get("items", [])) for b in all_briefs)
    total_edge = sum(
        sum(1 for it in b.get("items", []) if it.get("domain") == "edge_ai")
        for b in all_briefs
    )

    lines = [
        "---",
        'title: "Trung tâm Bản tin Công nghệ (MOC)"',
        "type: moc",
        "status: active",
        f"updated: {latest_date}",
        f"total_editions: {len(all_briefs)}",
        f"total_items: {total_items}",
        "tags: [tech-brief, moc]",
        "auto_generated: true",
        "---",
        "",
        "# Trung tâm Bản tin Công nghệ & Edge AI",
        "",
        f"> [!info] Kho lưu trữ tự động cập nhật sau mỗi lần chạy `/tech-brief` — Hiện có **{len(all_briefs)} kỳ bản tin**, **{total_items} bài viết** (trong đó **{total_edge} bài Edge AI**).",
        "",
        "## 1. Tra cứu nhanh theo 5 chuyên mục",
        "",
    ]
    for dom_id, meta in DOMAINS.items():
        note_stem = DOMAIN_TOPIC_FILES[dom_id]
        lines.append(f"- [[{note_stem}|{meta['label']}]]")

    lines.extend([
        "",
        "## 2. Bản tin gần đây",
        "",
    ])
    for b in all_briefs[:14]:
        d = str(b["date"])
        top = b.get("meta_trends", [{}])[0].get("title", "") if b.get("meta_trends") else ""
        lines.append(f"- [[{d} - Tech Brief|{d}]] (Rev #{b.get('revision', 1)}, {len(b.get('items', []))} tin) — {top}")

    lines.extend([
        "",
        "## 3. Bảng cơ sở dữ liệu động (Obsidian Bases)",
        "",
        f"![[{BASE_FILENAME}#Bản tin mới nhất]]",
        "",
    ])
    _atomic_write_guarded(target, "\n".join(lines))
    return target


def sync_obsidian_archive(
    brief_data: dict[str, Any],
    obsidian_dir: Path = DEFAULT_OBSIDIAN_DIR,
    data_dir: Path = DATA_DIR,
) -> dict[str, Any]:
    """Export daily brief and refresh MOC, Obsidian Base, and 5 topic rollup notes."""
    all_briefs = _load_all_briefs(data_dir, brief_data)
    daily_path = _write_daily_note(brief_data, obsidian_dir)
    topic_paths = _write_topic_rollups(all_briefs, obsidian_dir)
    base_path = _write_base_file(obsidian_dir)
    moc_path = _write_moc_file(all_briefs, obsidian_dir)
    return {
        "daily": daily_path,
        "moc": moc_path,
        "base": base_path,
        "topics": topic_paths,
        "editions_indexed": len(all_briefs),
    }

"""Deduplication, domain refinement, quota scoring, and atomic JSON persistence."""

from __future__ import annotations

import hashlib
import json
import os
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

from . import SCHEMA_VERSION
from .config import (
    DOMAINS,
    MAX_ITEMS_PER_SOURCE,
    MAX_PAYLOAD_BYTES,
    MAX_TOTAL_CANDIDATES,
    SEEN_RETENTION_DAYS,
    SOURCES,
)

_TRACKING_PARAMS = {"fbclid", "gclid", "mc_cid", "mc_eid", "ref", "source"}
_NON_ALNUM_KEEP_DOT = re.compile(r"[^a-z0-9.\s]+")
_MULTI_WS = re.compile(r"\s+")
_AGGREGATOR_IDS = {"hn_top", "lobsters", "cnx_software", "arxiv_cs_ar", "nvidia_news",
                   "nvidia_dev", "hf_blog", "hackaday", "electronics_lab", "ieee_spectrum",
                   "lwn", "adafruit_blog", "linuxgizmos"}
_BROAD = {"hn_top", "lobsters", "lwn", "hackaday", "adafruit_blog", "ieee_spectrum", "cnx_software"}
_TOPIC = re.compile(
    r"\b(?:pcb|kicad|altium|eda|schematic|impedance|soldering|gerber|firmware|esp32\w*|stm32\w*|"
    r"microcontrollers?|mcu|arduino|zephyr|freertos|rtos|embedded|raspberry pi|fpga|risc-v|"
    r"ai|llms?|gpu|npu|tinyml|inference|neural|machine learning|semiconductors?|soc|"
    r"transformers?|quantization|openai|gemini|claude|cuda|pytorch)\b", re.I
)
_VENDOR = {"nvidia_news", "nvidia_dev", "openai_news", "google_ai_blog", "st_blog",
           "espressif_dev", "arduino", "siemens_eda", "altium", "aws_iot"}


def atomic_write_json(path: Path, data: Any) -> None:
    """Write JSON UTF-8 atomically using a temp file and os.replace."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_name(f"{path.name}.tmp.{os.getpid()}")
    tmp_path.write_bytes(json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8"))
    os.replace(tmp_path, path)


def load_json_safe(path: Path, default: Any) -> Any:
    """Read UTF-8 JSON file or return default if missing/corrupt."""
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return default


def canonicalize_url(url: str) -> str:
    """Validate http/https URL and strip tracking query params, fragments, and trailing slash."""
    raw = (url or "").strip()
    parsed = urlparse(raw)
    if parsed.scheme.lower() not in ("http", "https") or not parsed.netloc:
        return ""
    query_pairs = [
        (k, v)
        for k, v in parse_qsl(parsed.query, keep_blank_values=False)
        if not k.lower().startswith("utm_") and k.lower() not in _TRACKING_PARAMS
    ]
    clean_path = parsed.path.rstrip("/") or "/"
    return urlunparse((
        parsed.scheme.lower(),
        parsed.netloc.lower(),
        clean_path,
        "",
        urlencode(query_pairs, doseq=True),
        "",
    ))


def normalize_title_key(title: str) -> str:
    """Normalize title for 72h dedup while preserving version numbers like v6.12."""
    lowered = (title or "").lower()
    cleaned = _NON_ALNUM_KEEP_DOT.sub(" ", lowered)
    return _MULTI_WS.sub(" ", cleaned).strip()


def infer_domain(item: dict[str, Any]) -> str:
    """Refine domain for broad/aggregator sources using priority-ordered keyword matching."""
    default_domain = item.get("domain", "ai_core")
    if item.get("source_id") not in _AGGREGATOR_IDS:
        return default_domain
    title = item.get("title", "").lower()
    summary = item.get("summary", "").lower()
    if re.search(r"\b(pcb|pcbs|kicad|altium|gerber|signal integrity|power integrity)\b", title):
        return "pcb_hw"
    if re.search(r"\b(edge ai|tinyml|on-device|jetson|npu|esp-dl|cmsis-nn)\b", title):
        return "edge_ai"
    if re.search(r"\b(esp32|stm32|raspberry pi|arduino|firmware|rtos|zephyr|microcontroller)", title):
        return "embedded_mcu"
    if item.get("source_id") in {"hf_blog", "nvidia_dev"}:
        default_domain = "ai_core"
    best_domain = default_domain
    best_hits = 0
    for domain_id, meta in DOMAINS.items():
        if domain_id == "pcb_hw" and not re.search(
            r"\b(pcbs?|kicad|altium|gerber|schematic|eda|stackup|impedance|circuit|soldering|decoupling|emi|emc)\b",
            title + " " + summary,
        ):
            continue
        hits = 0
        for kw in meta["keywords"]:
            # Avoid matching BLE in "available", SPI in "inspire" or EMI in "semiconductor".
            pattern = re.escape(kw)
            if len(kw) <= 4 and kw.isalpha():
                pattern = r"(?<![a-z])" + pattern + r"(?![a-z])"
            hits += 3 if re.search(pattern, title) else int(bool(re.search(pattern, summary)))
        if hits > best_hits:
            best_hits = hits
            best_domain = domain_id
    return best_domain


def _parse_dt(iso_str: str) -> datetime:
    try:
        dt = datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except ValueError:
        return datetime.now(timezone.utc)


def _compute_score(item: dict[str, Any], now_utc: datetime) -> tuple[float, dict[str, float]]:
    age_hours = max(0.0, (now_utc - _parse_dt(item["published_at"])).total_seconds() / 3600.0)
    recency = round(max(0.0, 40.0 - (age_hours * 0.45)), 2)
    tier_bonus = 18.0 if item.get("tier") == "primary" else 6.0
    cross_source = round(min(24.0, (item.get("cross_source_count", 1) - 1) * 12.0), 2)
    community = round(min(15.0, float(item.get("community_score", 0)) / 25.0), 2)
    focus_bonus = {"pcb_hw": 10, "embedded_mcu": 10, "edge_ai": 8, "ai_core": 5}.get(item["domain"], 0)
    if item["domain"] == "pcb_hw" and re.search(
        r"pcb|kicad|altium|schematic|signal integrity|power integrity|stackup|gerber|circuit design",
        item["title"], re.I
    ):
        focus_bonus += 10
    if item["domain"] == "embedded_mcu" and re.search(
        r"firmware|zephyr|freertos|esp-idf|stm32|esp32|microcontroller|embedded linux|rtos",
        item["title"], re.I
    ):
        focus_bonus += 10
    if item.get("source_id") in _VENDOR | {"kicad_blog", "gh_kicad"}:
        focus_bonus += 8
    total = round(recency + tier_bonus + cross_source + community + focus_bonus, 2)
    return total, {
        "recency": recency,
        "tier_bonus": tier_bonus,
        "cross_source": cross_source,
        "community": community,
        "focus_bonus": focus_bonus,
    }


def _select_with_quotas(candidates: list[dict[str, Any]]) -> list[dict[str, Any]]:
    source_caps = {
        s["id"]: int(s.get("max_per_source", MAX_ITEMS_PER_SOURCE))
        for s in SOURCES
    }
    by_domain: dict[str, list[dict[str, Any]]] = {d: [] for d in DOMAINS}
    for c in candidates:
        by_domain.setdefault(c["domain"], []).append(c)
    for bucket in by_domain.values():
        bucket.sort(key=lambda x: x["score"], reverse=True)

    selected: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    source_counts: dict[str, int] = {}

    for domain_id, meta in DOMAINS.items():
        taken = 0
        for item in by_domain.get(domain_id, []):
            if taken >= meta["quota"]:
                break
            sid = item.get("source_id", "")
            cap = source_caps.get(sid, MAX_ITEMS_PER_SOURCE)
            if item["id"] in seen_ids or source_counts.get(sid, 0) >= cap:
                continue
            selected.append(item)
            seen_ids.add(item["id"])
            source_counts[sid] = source_counts.get(sid, 0) + 1
            taken += 1

    if len(selected) < MAX_TOTAL_CANDIDATES:
        leftovers = [c for c in candidates if c["id"] not in seen_ids]
        leftovers.sort(key=lambda x: x["score"], reverse=True)
        for item in leftovers:
            if len(selected) >= MAX_TOTAL_CANDIDATES:
                break
            sid = item.get("source_id", "")
            cap = source_caps.get(sid, MAX_ITEMS_PER_SOURCE)
            if source_counts.get(sid, 0) >= cap:
                continue
            selected.append(item)
            seen_ids.add(item["id"])
            source_counts[sid] = source_counts.get(sid, 0) + 1

    selected.sort(key=lambda x: (DOMAINS.get(x["domain"], {}).get("priority", 9), -x["score"]))
    return selected[:MAX_TOTAL_CANDIDATES]


def _enforce_byte_cap(payload: dict[str, Any]) -> dict[str, Any]:
    def fits() -> bool:
        funnel = payload["funnel"]
        funnel["final_candidates"] = len(payload["items"])
        while True:
            size = len(json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8"))
            if size == funnel["payload_bytes"]:
                return size <= MAX_PAYLOAD_BYTES
            funnel["payload_bytes"] = size

    if fits():
        return payload
    for limit in (280, 180, 100):
        for item in payload["items"]:
            if len(item["summary"]) > limit:
                item["summary"] = item["summary"][: limit - 1].rstrip() + "…"
        if fits():
            return payload
    while payload["items"]:
        counts: dict[str, int] = {}
        for it in payload["items"]:
            d = it.get("domain", "")
            counts[d] = counts.get(d, 0) + 1
        # Preserve editorial proportions when the byte limit forces trimming.
        pressure = {d: n / DOMAINS.get(d, {}).get("quota", 1) for d, n in counts.items()}
        max_count = max(pressure.values())
        drop_idx = max(
            (i for i, it in enumerate(payload["items"]) if pressure[it["domain"]] == max_count),
            key=lambda i: (-payload["items"][i].get("score", 0.0), i),
        )
        payload["items"].pop(drop_idx)
        if fits():
            break
    return payload


def build_candidates(
    raw_items: list[dict[str, Any]],
    source_health: list[dict[str, Any]],
    seen_index: dict[str, str],
    now_utc: datetime | None = None,
    max_age_days: int = 7,
) -> tuple[dict[str, Any], dict[str, Any], dict[str, str]]:
    """Filter, deduplicate, score, and package compact candidates and health telemetry."""
    now = (now_utc or datetime.now(timezone.utc)).replace(microsecond=0)
    run_id = now.strftime("run-%Y%m%dT%H%M%SZ")
    primary_cutoff = now - timedelta(days=max_age_days)
    community_cutoff = now - timedelta(days=min(3, max_age_days))

    recent_items: list[dict[str, Any]] = []
    for raw in raw_items:
        title = raw.get("title", "")
        if raw.get("source_id") in _BROAD and not _TOPIC.search(title + " " + raw.get("summary", "")[:85]):
            continue
        if raw.get("source_id") == "adafruit_blog" and not _TOPIC.search(title):
            continue
        if raw.get("source_id") == "gh_executorch" and title.startswith("ciflow/"):
            continue
        canon = canonicalize_url(raw.get("url", ""))
        if not canon:
            continue
        pub_dt = _parse_dt(raw.get("published_at", ""))
        cutoff = primary_cutoff if raw.get("tier") == "primary" else community_cutoff
        if pub_dt < cutoff:
            continue
        item = dict(raw)
        item["canonical_url"] = canon
        item["domain"] = infer_domain(item)
        recent_items.append(item)

    dedup_by_url: dict[str, dict[str, Any]] = {}
    dedup_by_title: dict[str, str] = {}
    for item in recent_items:
        canon = item["canonical_url"]
        title_key = normalize_title_key(item.get("title", ""))
        target_key = canon if canon in dedup_by_url else dedup_by_title.get(title_key, "")

        if target_key and target_key in dedup_by_url:
            existing = dedup_by_url[target_key]
            if item["source"] not in existing["also_seen_on"] and item["source"] != existing["source"]:
                existing["also_seen_on"].append(item["source"])
                existing["cross_source_count"] += 1
            if item.get("discussion_url") and not existing.get("discussion_url"):
                existing["discussion_url"] = item["discussion_url"]
            if item.get("image_url") and not existing.get("image_url"):
                existing["image_url"] = item["image_url"]
            existing["community_score"] = max(existing.get("community_score", 0), item.get("community_score", 0))
            if len(item.get("summary", "")) > len(existing.get("summary", "")):
                existing["summary"] = item["summary"]
            continue

        item_id = hashlib.sha256(canon.encode("utf-8")).hexdigest()[:12]
        entry = {
            "id": item_id,
            "title": item["title"],
            "url": item["url"],
            "canonical_url": canon,
            "discussion_url": item.get("discussion_url", ""),
            "image_url": item.get("image_url", ""),
            "source_id": item["source_id"],
            "source": item["source"],
            "domain": item["domain"],
            "tier": item["tier"],
            "published_at": item["published_at"],
            "summary": item.get("summary", ""),
            "cross_source_count": 1,
            "also_seen_on": [],
            "community_score": item.get("community_score", 0),
        }
        dedup_by_url[canon] = entry
        if title_key:
            dedup_by_title[title_key] = canon

    candidates = list(dedup_by_url.values())
    for c in candidates:
        score, breakdown = _compute_score(c, now)
        c["score"] = score
        c["score_breakdown"] = breakdown
        c.pop("community_score", None)

    selected = _select_with_quotas(candidates)
    candidates_payload = {
        "schema_version": SCHEMA_VERSION,
        "run_id": run_id,
        "generated_at": now.isoformat(),
        "funnel": {
            "total_fetched": len(raw_items),
            "after_time_filter": len(recent_items),
            "after_dedup": len(candidates),
            "final_candidates": len(selected),
            "payload_bytes": 0,
        },
        "items": selected,
    }
    candidates_payload = _enforce_byte_cap(candidates_payload)

    health_summary = {
        "total": len(source_health),
        "ok": sum(1 for h in source_health if h["status"] == "ok"),
        "not_modified": sum(1 for h in source_health if h["status"] == "not_modified"),
        "failed": sum(1 for h in source_health if h["status"] not in ("ok", "not_modified")),
    }
    health_payload = {
        "schema_version": SCHEMA_VERSION,
        "run_id": run_id,
        "generated_at": now.isoformat(),
        "summary": health_summary,
        "sources": source_health,
    }

    retain_cutoff = (now - timedelta(days=SEEN_RETENTION_DAYS)).isoformat()
    updated_seen = {k: v for k, v in seen_index.items() if v >= retain_cutoff}
    for c in selected:
        updated_seen[c["canonical_url"]] = now.isoformat()

    return candidates_payload, health_payload, updated_seen

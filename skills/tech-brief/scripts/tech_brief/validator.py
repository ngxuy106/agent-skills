"""Schema, domain, URL protocol, and verbatim candidate URL validation for Tier 2 briefs."""

from __future__ import annotations

import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from . import SCHEMA_VERSION
from .config import DATA_DIR, DOMAINS, RAW_CANDIDATES_PATH
from .processor import atomic_write_json, load_json_safe

_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_VALID_SIGNALS = {"high", "medium", "emerging"}


def _is_http_url(url: Any) -> bool:
    if not isinstance(url, str) or not url.strip():
        return False
    parsed = urlparse(url.strip())
    return parsed.scheme.lower() in ("http", "https") and bool(parsed.netloc)


def validate_brief(
    brief_data: dict[str, Any],
    raw_candidates_data: dict[str, Any] | None = None,
) -> tuple[bool, list[str]]:
    """Validate brief_YYYY-MM-DD.json structure, enums, URLs, and raw_candidates grounding."""
    errors: list[str] = []
    if not isinstance(brief_data, dict):
        return False, ["Root brief payload must be a JSON object."]

    if brief_data.get("schema_version") != SCHEMA_VERSION:
        errors.append(f"schema_version must equal {SCHEMA_VERSION}.")

    date_val = brief_data.get("date", "")
    if not isinstance(date_val, str) or not _DATE_RE.match(date_val):
        errors.append("date must match YYYY-MM-DD.")

    if not isinstance(brief_data.get("generated_at"), str) or not brief_data["generated_at"].strip():
        errors.append("generated_at must be a non-empty ISO-8601 string.")

    rev = brief_data.get("revision")
    if not isinstance(rev, int) or rev < 1:
        errors.append("revision must be an integer >= 1.")

    trends = brief_data.get("meta_trends")
    if not isinstance(trends, list) or not trends:
        errors.append("meta_trends must be a non-empty list.")
    else:
        for idx, trend in enumerate(trends):
            if not isinstance(trend, dict):
                errors.append(f"meta_trends[{idx}] must be an object.")
                continue
            for key in ("title", "summary"):
                if not isinstance(trend.get(key), str) or not trend[key].strip():
                    errors.append(f"meta_trends[{idx}].{key} must be a non-empty string.")
            t_domains = trend.get("domains")
            if not isinstance(t_domains, list) or not t_domains:
                errors.append(f"meta_trends[{idx}].domains must be a non-empty list.")
            else:
                for d in t_domains:
                    if d not in DOMAINS:
                        errors.append(f"meta_trends[{idx}] invalid domain: {d!r}.")
            sig = trend.get("signal_level", "medium")
            if sig not in _VALID_SIGNALS:
                errors.append(f"meta_trends[{idx}].signal_level invalid: {sig!r}.")

    allowed_urls: set[str] | None = None
    if raw_candidates_data is not None:
        allowed_urls = set()
        for cand in raw_candidates_data.get("items", []):
            for field in ("url", "canonical_url", "discussion_url"):
                val = (cand.get(field) or "").strip()
                if val:
                    allowed_urls.add(val)

    items = brief_data.get("items")
    if not isinstance(items, list) or not items:
        errors.append("items must be a non-empty list.")
    else:
        for idx, item in enumerate(items):
            if not isinstance(item, dict):
                errors.append(f"items[{idx}] must be an object.")
                continue
            for req in ("id", "title", "url", "source", "domain", "published_at", "summary_vi", "why_it_matters_vi"):
                if not isinstance(item.get(req), str) or not item[req].strip():
                    errors.append(f"items[{idx}].{req} must be a non-empty string.")
            if item.get("domain") not in DOMAINS:
                errors.append(f"items[{idx}].domain invalid: {item.get('domain')!r}.")
            url = (item.get("url") or "").strip()
            if not _is_http_url(url):
                errors.append(f"items[{idx}].url must be http/https: {url!r}.")
            elif allowed_urls is not None and url not in allowed_urls:
                errors.append(f"items[{idx}].url not found verbatim in raw_candidates.json: {url!r}.")
            disc = (item.get("discussion_url") or "").strip()
            if disc and not _is_http_url(disc):
                errors.append(f"items[{idx}].discussion_url must be http/https: {disc!r}.")
            img = (item.get("image_url") or "").strip()
            if img and not _is_http_url(img):
                errors.append(f"items[{idx}].image_url must be http/https: {img!r}.")
            tags = item.get("tags")
            if not isinstance(tags, list):
                errors.append(f"items[{idx}].tags must be a list.")

    return len(errors) == 0, errors


def save_validated_brief(
    brief_data: dict[str, Any],
    raw_candidates_path: Path = RAW_CANDIDATES_PATH,
    data_dir: Path = DATA_DIR,
) -> tuple[Path, int]:
    """Validate brief against raw_candidates, increment same-day revision, and save atomically."""
    raw_data = load_json_safe(raw_candidates_path, None)
    date_str = str(brief_data.get("date") or datetime.now(timezone.utc).strftime("%Y-%m-%d"))
    target_path = data_dir / f"brief_{date_str}.json"
    existing = load_json_safe(target_path, None)
    next_rev = int(existing.get("revision", 0)) + 1 if isinstance(existing, dict) else 1

    enriched = dict(brief_data)
    enriched["schema_version"] = SCHEMA_VERSION
    enriched["date"] = date_str
    enriched["revision"] = max(int(enriched.get("revision") or 1), next_rev)
    enriched["generated_at"] = datetime.now(timezone.utc).replace(microsecond=0).isoformat()

    ok, errors = validate_brief(enriched, raw_data)
    if not ok:
        raise ValueError("Brief validation failed:\n- " + "\n- ".join(errors))

    atomic_write_json(target_path, enriched)
    return target_path, enriched["revision"]

"""HTTP fetcher and stdlib parsers for RSS, Atom, Hacker News, and HF Daily Papers."""

from __future__ import annotations

import html
import json
import re
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from typing import Any

from .config import FETCH_TIMEOUT_SEC, HOST_DELAYS_SEC, MAX_SUMMARY_CHARS, USER_AGENT

_TAG_RE = re.compile(r"<[^>]+>")
_WS_RE = re.compile(r"\s+")
_IMG_SRC_RE = re.compile(r"""<img[^>]+src=["'](https?://[^"']+)["']""", re.IGNORECASE)


def clean_text(raw: str | None, max_chars: int = MAX_SUMMARY_CHARS) -> str:
    """Strip HTML tags, unescape entities, normalize whitespace, and truncate."""
    if not raw:
        return ""
    text = html.unescape(_TAG_RE.sub(" ", raw))
    text = _WS_RE.sub(" ", text).strip()
    if len(text) <= max_chars:
        return text
    return text[: max_chars - 1].rstrip() + "…"


def parse_timestamp(raw: str | None) -> str:
    """Parse RFC 2822 or ISO-8601 date string into UTC ISO-8601 string."""
    if not raw or not raw.strip():
        return datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    val = raw.strip()
    try:
        dt = datetime.fromisoformat(val.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc).replace(microsecond=0).isoformat()
    except ValueError:
        pass
    try:
        dt = parsedate_to_datetime(val)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc).replace(microsecond=0).isoformat()
    except (TypeError, ValueError):
        return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def _local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1].lower()


def _child_text(elem: ET.Element, names: tuple[str, ...]) -> str:
    for child in elem:
        if _local_name(child.tag) in names:
            text = "".join(child.itertext()).strip()
            if text:
                return text
    return ""


def _atom_link(entry: ET.Element) -> str:
    fallback = ""
    for child in entry:
        if _local_name(child.tag) != "link":
            continue
        href = (child.attrib.get("href") or "").strip()
        rel = (child.attrib.get("rel") or "alternate").strip().lower()
        if href and rel == "alternate":
            return href
        if href and not fallback:
            fallback = href
    return fallback or _child_text(entry, ("id",))


def _is_usable_thumbnail(url: str) -> bool:
    low = url.lower()
    if not low.startswith(("http://", "https://")):
        return False
    return not any(skip in low for skip in ("avatars.githubusercontent.com", "gravatar.com", "/favicon"))


def _extract_image_url(node: ET.Element, raw_html: str = "") -> str:
    for child in node.iter():
        lname = _local_name(child.tag)
        if lname in ("content", "thumbnail"):
            url = (child.attrib.get("url") or "").strip()
            mtype = (child.attrib.get("type") or "").lower()
            medium = (child.attrib.get("medium") or "").lower()
            if _is_usable_thumbnail(url) and (
                lname == "thumbnail" or medium == "image" or mtype.startswith("image/") or not mtype
            ):
                return url
        elif lname == "enclosure":
            url = (child.attrib.get("url") or "").strip()
            mtype = (child.attrib.get("type") or "").lower()
            if _is_usable_thumbnail(url) and mtype.startswith("image/"):
                return url
    if raw_html:
        m = _IMG_SRC_RE.search(raw_html)
        if m:
            candidate = html.unescape(m.group(1)).strip()
            if _is_usable_thumbnail(candidate):
                return candidate
    return ""


def parse_rss_or_atom(xml_bytes: bytes, source: dict[str, Any]) -> list[dict[str, Any]]:
    """Parse RSS 2.0 or Atom XML bytes into normalized raw item dicts."""
    root = ET.fromstring(xml_bytes)
    items: list[dict[str, Any]] = []
    root_name = _local_name(root.tag)

    if root_name == "feed":
        for entry in root:
            if _local_name(entry.tag) != "entry":
                continue
            title = clean_text(_child_text(entry, ("title",)), max_chars=240)
            url = _atom_link(entry)
            pub = parse_timestamp(_child_text(entry, ("published", "updated")))
            raw_desc = _child_text(entry, ("summary", "content"))
            summary = clean_text(raw_desc)
            img = _extract_image_url(entry, raw_desc)
            if title and url:
                items.append(_make_item(source, title, url, pub, summary, image_url=img))
        return items

    for node in root.iter():
        if _local_name(node.tag) != "item":
            continue
        title = clean_text(_child_text(node, ("title",)), max_chars=240)
        url = _child_text(node, ("link", "guid"))
        pub = parse_timestamp(_child_text(node, ("pubdate", "date", "published", "updated")))
        raw_desc = _child_text(node, ("description", "encoded", "summary", "content"))
        summary = clean_text(raw_desc)
        img = _extract_image_url(node, raw_desc)
        if title and url:
            items.append(_make_item(source, title, url, pub, summary, image_url=img))
    return items


def parse_hn_algolia(json_bytes: bytes, source: dict[str, Any]) -> list[dict[str, Any]]:
    """Parse Hacker News Algolia JSON search_by_date response."""
    payload = json.loads(json_bytes.decode("utf-8", errors="replace"))
    items: list[dict[str, Any]] = []
    for hit in payload.get("hits", []):
        title = clean_text(hit.get("title"), max_chars=240)
        obj_id = hit.get("objectID")
        discussion_url = f"https://news.ycombinator.com/item?id={obj_id}" if obj_id else ""
        url = (hit.get("url") or discussion_url).strip()
        if not title or not url:
            continue
        points = int(hit.get("points") or 0)
        comments = int(hit.get("num_comments") or 0)
        summary = clean_text(hit.get("story_text") or f"Hacker News: {points} points, {comments} comments.")
        item = _make_item(source, title, url, parse_timestamp(hit.get("created_at")), summary)
        item["discussion_url"] = discussion_url
        item["community_score"] = points
        items.append(item)
    return items


def parse_hf_papers(json_bytes: bytes, source: dict[str, Any]) -> list[dict[str, Any]]:
    """Parse Hugging Face Daily Papers JSON API response."""
    payload = json.loads(json_bytes.decode("utf-8", errors="replace"))
    if not isinstance(payload, list):
        return []
    items: list[dict[str, Any]] = []
    for entry in payload:
        paper = entry.get("paper") or {}
        paper_id = str(paper.get("id") or "").strip()
        title = clean_text(paper.get("title") or entry.get("title"), max_chars=240)
        if not paper_id or not title:
            continue
        url = f"https://huggingface.co/papers/{paper_id}"
        summary = clean_text(paper.get("summary") or entry.get("summary"))
        pub = parse_timestamp(entry.get("publishedAt") or paper.get("publishedAt"))
        item = _make_item(source, title, url, pub, summary)
        item["community_score"] = int(paper.get("upvotes") or 0)
        items.append(item)
    return items


def _make_item(
    source: dict[str, Any],
    title: str,
    url: str,
    published_at: str,
    summary: str,
    image_url: str = "",
) -> dict[str, Any]:
    return {
        "title": title,
        "url": url,
        "discussion_url": "",
        "image_url": image_url,
        "source_id": source["id"],
        "source": source["name"],
        "domain": source["domain"],
        "tier": source["tier"],
        "published_at": published_at,
        "summary": summary,
        "community_score": 0,
    }


def _parse_by_kind(data: bytes, source: dict[str, Any]) -> list[dict[str, Any]]:
    kind = source["kind"]
    if kind in ("rss", "atom"):
        return parse_rss_or_atom(data, source)
    if kind == "hn_api":
        return parse_hn_algolia(data, source)
    if kind == "hf_papers":
        return parse_hf_papers(data, source)
    raise ValueError(f"Unsupported source kind: {kind}")


def fetch_single_source(
    source: dict[str, Any],
    http_cache: dict[str, dict[str, Any]],
) -> tuple[list[dict[str, Any]], dict[str, Any], dict[str, Any] | None]:
    """Fetch and parse one source with per-source error isolation and ETag/Last-Modified."""
    started = time.perf_counter()
    sid = source["id"]
    cached = http_cache.get(sid) or {}
    headers = {"User-Agent": USER_AGENT, "Accept": "application/rss+xml, application/atom+xml, application/json, text/xml;q=0.9, */*;q=0.8"}
    if cached.get("etag"):
        headers["If-None-Match"] = cached["etag"]
    if cached.get("last_modified"):
        headers["If-Modified-Since"] = cached["last_modified"]

    req = urllib.request.Request(source["url"], headers=headers)
    status = "ok"
    http_status: int | None = None
    error_type = ""
    error_message = ""
    items: list[dict[str, Any]] = []
    new_cache: dict[str, Any] | None = None

    try:
        with urllib.request.urlopen(req, timeout=FETCH_TIMEOUT_SEC) as resp:
            http_status = int(getattr(resp, "status", 200))
            body = resp.read()
            items = _parse_by_kind(body, source)
            new_cache = {
                "etag": resp.headers.get("ETag", ""),
                "last_modified": resp.headers.get("Last-Modified", ""),
                "items": items[:40],
            }
    except urllib.error.HTTPError as exc:
        http_status = int(exc.code)
        if http_status == 304 and isinstance(cached.get("items"), list):
            status = "not_modified"
            items = cached["items"]
        else:
            status = "http_error"
            error_type = "HTTPError"
            error_message = f"HTTP {exc.code}: {exc.reason}"
    except TimeoutError as exc:
        status = "timeout"
        error_type = "TimeoutError"
        error_message = str(exc) or "Request timed out"
    except (ET.ParseError, json.JSONDecodeError, UnicodeDecodeError, ValueError) as exc:
        status = "parse_error"
        error_type = type(exc).__name__
        error_message = str(exc)[:180]
    except Exception as exc:
        status = "network_error"
        error_type = type(exc).__name__
        error_message = str(exc)[:180]

    latency_ms = int((time.perf_counter() - started) * 1000)
    health = {
        "source_id": sid,
        "name": source["name"],
        "domain": source["domain"],
        "status": status,
        "http_status": http_status,
        "latency_ms": latency_ms,
        "items_fetched": len(items),
        "error_type": error_type,
        "error_message": error_message,
    }
    return items, health, new_cache


def fetch_all_sources(
    sources: list[dict[str, Any]],
    http_cache: dict[str, dict[str, Any]],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, dict[str, Any]]]:
    """Fetch host groups concurrently while serializing requests within each host group."""
    groups: dict[str, list[dict[str, Any]]] = {}
    for src in sources:
        groups.setdefault(src.get("host_group", src["id"]), []).append(src)

    def _run_group(group_name: str, group_sources: list[dict[str, Any]]) -> list[tuple[list[dict[str, Any]], dict[str, Any], dict[str, Any] | None]]:
        delay = HOST_DELAYS_SEC.get(group_name, 0.0)
        results = []
        for idx, src in enumerate(group_sources):
            if idx > 0 and delay > 0:
                time.sleep(delay)
            results.append(fetch_single_source(src, http_cache))
        return results

    all_items: list[dict[str, Any]] = []
    all_health: list[dict[str, Any]] = []
    updated_cache = dict(http_cache)

    with ThreadPoolExecutor(max_workers=min(6, max(1, len(groups)))) as pool:
        futures = {pool.submit(_run_group, gname, gsrcs): gname for gname, gsrcs in groups.items()}
        for fut in as_completed(futures):
            for items, health, new_cache in fut.result():
                all_items.extend(items)
                all_health.append(health)
                if new_cache is not None:
                    updated_cache[health["source_id"]] = new_cache

    source_order = {s["id"]: i for i, s in enumerate(sources)}
    all_health.sort(key=lambda h: source_order.get(h["source_id"], 999))
    return all_items, all_health, updated_cache

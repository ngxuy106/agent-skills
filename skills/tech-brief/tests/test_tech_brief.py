"""Unit tests for tools/tech_brief package."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from tech_brief import SCHEMA_VERSION
from tech_brief.config import MAX_PAYLOAD_BYTES, MAX_SUMMARY_CHARS
from tech_brief.fetcher import parse_hf_papers, parse_hn_algolia, parse_rss_or_atom
from tech_brief.processor import atomic_write_json, infer_domain, build_candidates, canonicalize_url, normalize_title_key
from tech_brief.renderer import export_obsidian_markdown, render_html
from tech_brief.validator import save_validated_brief, validate_brief


class TechBriefTests(unittest.TestCase):
    def test_engineering_domains(self):
        for title, domain in [
            ("KiCad PCB layout for ESP32", "pcb_hw"),
            ("TinyML on STM32", "edge_ai"),
            ("Firmware for Raspberry Pi", "embedded_mcu"),
            ("Available semiconductor devices", "silicon_tech"),
        ]:
            self.assertEqual(infer_domain({"source_id": "hn_top", "title": title, "domain": "ai_core"}), domain)

    def test_reject_off_topic_and_measure_disk_bytes(self):
        now = datetime.now(timezone.utc)
        raw = [dict(source_id="adafruit_blog", source="Adafruit", tier="primary", domain="pcb_hw",
                    title=t, published_at=now.isoformat(), url=f"https://example.org/{i}", summary="Điện tử")
               for i, t in enumerate(["PyCon ticket sale", "PCB design"])]
        payload, _, _ = build_candidates(raw, [], {}, now_utc=now)
        self.assertEqual([x["title"] for x in payload["items"]], ["PCB design"])
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "candidates.json"
            atomic_write_json(target, payload)
            self.assertEqual(target.stat().st_size, payload["funnel"]["payload_bytes"])

    def test_canonicalize_url_strips_tracking_and_rejects_javascript(self) -> None:
        self.assertEqual(
            canonicalize_url("https://Example.COM/post/?utm_source=hn&id=42&fbclid=abc#top"),
            "https://example.com/post?id=42",
        )
        self.assertEqual(canonicalize_url("javascript:alert(1)"), "")
        self.assertEqual(canonicalize_url("file:///c:/test"), "")

    def test_title_dedup_preserves_version_numbers(self) -> None:
        k1 = normalize_title_key("STM32CubeMX v6.12 Released!")
        k2 = normalize_title_key("STM32CubeMX v6.13 Released!")
        self.assertNotEqual(k1, k2)
        self.assertIn("6.12", k1)
        self.assertIn("6.13", k2)

    def test_parsers_strip_html_and_truncate(self) -> None:
        long_html = "<p>Hello <b>Edge AI</b></p> " + ("x" * 600)
        rss_xml = f"""<?xml version="1.0" encoding="utf-8"?>
        <rss version="2.0" xmlns:media="http://search.yahoo.com/mrss/"><channel><item>
          <title>TinyML &amp; NPU</title>
          <link>https://example.com/tinyml</link>
          <pubDate>Tue, 16 Dec 2026 10:00:00 GMT</pubDate>
          <media:content url="https://example.com/img/npu.png" medium="image" />
          <description><![CDATA[{long_html}]]></description>
        </item></channel></rss>""".encode("utf-8")
        src = {"id": "s1", "name": "Src", "domain": "edge_ai", "tier": "primary"}
        items = parse_rss_or_atom(rss_xml, src)
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["title"], "TinyML & NPU")
        self.assertEqual(items[0]["image_url"], "https://example.com/img/npu.png")
        self.assertNotIn("<b>", items[0]["summary"])
        self.assertLessEqual(len(items[0]["summary"]), MAX_SUMMARY_CHARS)

        atom_xml = b"""<?xml version="1.0" encoding="utf-8"?>
        <feed xmlns="http://www.w3.org/2005/Atom">
          <entry>
            <title>llama.cpp b4200</title>
            <link rel="alternate" href="https://github.com/ggml-org/llama.cpp/releases/tag/b4200"/>
            <updated>2026-12-16T08:00:00Z</updated>
            <summary>Quantization speedup</summary>
          </entry>
        </feed>"""
        atom_items = parse_rss_or_atom(atom_xml, src)
        self.assertEqual(len(atom_items), 1)
        self.assertTrue(atom_items[0]["url"].endswith("b4200"))

        hn_bytes = json.dumps({
            "hits": [{
                "objectID": "999",
                "title": "ESP32-P4 Edge AI",
                "url": "https://example.com/esp32-p4",
                "points": 210,
                "num_comments": 45,
                "created_at": "2026-12-16T09:00:00Z",
            }]
        }).encode("utf-8")
        hn_items = parse_hn_algolia(hn_bytes, {"id": "hn_top", "name": "HN", "domain": "ai_core", "tier": "community"})
        self.assertEqual(hn_items[0]["discussion_url"], "https://news.ycombinator.com/item?id=999")

        hf_bytes = json.dumps([{
            "publishedAt": "2026-12-16T07:00:00Z",
            "paper": {"id": "2612.00001", "title": "INT4 Edge Quant", "summary": "Fast", "upvotes": 50},
        }]).encode("utf-8")
        hf_items = parse_hf_papers(hf_bytes, {"id": "hf", "name": "HF", "domain": "ai_core", "tier": "primary"})
        self.assertEqual(hf_items[0]["url"], "https://huggingface.co/papers/2612.00001")

    def test_build_candidates_dedup_quota_and_byte_cap(self) -> None:
        now = datetime(2026, 12, 16, 12, 0, tzinfo=timezone.utc)
        raw = []
        # Cross-source duplicate: primary + HN
        raw.append({
            "title": "ESP-DL INT8 Quantization",
            "url": "https://example.com/esp-dl?utm_source=rss",
            "discussion_url": "",
            "source_id": "gh_esp_dl",
            "source": "Espressif ESP-DL",
            "domain": "edge_ai",
            "tier": "primary",
            "published_at": now.isoformat(),
            "summary": "Fast NPU kernels.",
            "community_score": 0,
        })
        raw.append({
            "title": "ESP-DL INT8 Quantization",
            "url": "https://example.com/esp-dl",
            "discussion_url": "https://news.ycombinator.com/item?id=123",
            "source_id": "hn_top",
            "source": "Hacker News",
            "domain": "ai_core",
            "tier": "community",
            "published_at": now.isoformat(),
            "summary": "HN thread.",
            "community_score": 500,
        })
        # Add bulk HN community items + primary PCB item to verify primary quota protection
        for i in range(25):
            raw.append({
                "title": f"Generic AI Post {i}",
                "url": f"https://example.com/ai/{i}",
                "discussion_url": f"https://news.ycombinator.com/item?id={i}",
                "source_id": "hn_top",
                "source": "Hacker News",
                "domain": "ai_core",
                "tier": "community",
                "published_at": now.isoformat(),
                "summary": "S" * 400,
                "community_score": 400,
            })
        raw.append({
            "title": "KiCad 9.0 DRC Update",
            "url": "https://kicad.org/blog/drc",
            "discussion_url": "",
            "source_id": "kicad_blog",
            "source": "KiCad Blog",
            "domain": "pcb_hw",
            "tier": "primary",
            "published_at": (now - timedelta(hours=4)).isoformat(),
            "summary": "PCB clearance improvements.",
            "community_score": 0,
        })

        cands, health, seen = build_candidates(raw, [{"source_id": "s1", "name": "S1", "domain": "edge_ai", "status": "ok"}], {}, now_utc=now)
        self.assertEqual(cands["funnel"]["after_dedup"], 27)
        self.assertLessEqual(cands["funnel"]["payload_bytes"], MAX_PAYLOAD_BYTES)
        urls = {it["url"] for it in cands["items"]}
        self.assertIn("https://kicad.org/blog/drc", urls)
        esp_item = next(it for it in cands["items"] if "esp-dl" in it["url"])
        self.assertEqual(esp_item["cross_source_count"], 2)
        self.assertEqual(esp_item["discussion_url"], "https://news.ycombinator.com/item?id=123")
        self.assertIn("https://kicad.org/blog/drc", seen)
        self.assertEqual(health["summary"]["ok"], 1)

    def test_validate_brief_and_revision_increment(self) -> None:
        raw_cands = {"items": [{"url": "https://example.com/a", "canonical_url": "https://example.com/a", "discussion_url": ""}]}
        valid_brief = {
            "schema_version": SCHEMA_VERSION,
            "date": "2026-12-16",
            "revision": 1,
            "generated_at": "2026-12-16T12:00:00+00:00",
            "meta_trends": [{"title": "Edge NPU", "summary": "Tăng tốc INT4", "domains": ["edge_ai"], "signal_level": "high"}],
            "items": [{
                "id": "abc",
                "title": "Valid Item",
                "url": "https://example.com/a",
                "source": "Test",
                "domain": "edge_ai",
                "published_at": "2026-12-16T10:00:00+00:00",
                "summary_vi": "Tóm tắt",
                "why_it_matters_vi": "Ý nghĩa",
                "tags": ["edge-ai"],
            }],
        }
        ok, errs = validate_brief(valid_brief, raw_cands)
        self.assertTrue(ok, errs)

        bad_url_brief = json.loads(json.dumps(valid_brief))
        bad_url_brief["items"][0]["url"] = "https://hallucinated.example.com/fake"
        ok_bad, errs_bad = validate_brief(bad_url_brief, raw_cands)
        self.assertFalse(ok_bad)
        self.assertTrue(any("not found verbatim" in e for e in errs_bad))

        xss_brief = json.loads(json.dumps(valid_brief))
        xss_brief["items"][0]["url"] = "javascript:alert(1)"
        ok_xss, _ = validate_brief(xss_brief, raw_cands)
        self.assertFalse(ok_xss)

        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            raw_p = tmp_dir / "raw.json"
            raw_p.write_text(json.dumps(raw_cands), encoding="utf-8")
            _, rev1 = save_validated_brief(valid_brief, raw_candidates_path=raw_p, data_dir=tmp_dir)
            _, rev2 = save_validated_brief(valid_brief, raw_candidates_path=raw_p, data_dir=tmp_dir)
            self.assertEqual(rev1, 1)
            self.assertEqual(rev2, 2)

    def test_render_html_xss_escape_and_obsidian_guard(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            obs_dir = tmp_dir / "obsidian"
            obs_dir.mkdir()
            brief = {
                "schema_version": SCHEMA_VERSION,
                "date": "2026-12-16",
                "revision": 1,
                "generated_at": "2026-12-16T12:00:00+00:00",
                "meta_trends": [{"title": "Trend </script><script>alert(1)</script>", "summary": "Test", "domains": ["edge_ai"], "signal_level": "high"}],
                "items": [{
                    "id": "1",
                    "title": "<script>alert('xss')</script>",
                    "url": "https://example.com/safe",
                    "source": "Src",
                    "domain": "edge_ai",
                    "published_at": "2026-12-16T10:00:00+00:00",
                    "summary_vi": "An toàn",
                    "why_it_matters_vi": "Kiểm tra XSS",
                    "tags": ["xss"],
                }],
            }
            (tmp_dir / "brief_2026-12-16.json").write_text(json.dumps(brief, ensure_ascii=False), encoding="utf-8")
            (tmp_dir / "source_health.json").write_text(json.dumps({"summary": {"total": 1, "ok": 1, "not_modified": 0, "failed": 0}, "sources": []}), encoding="utf-8")

            dated_html, idx_html = render_html(date_str="2026-12-16", data_dir=tmp_dir)
            html_content = dated_html.read_text(encoding="utf-8")
            self.assertTrue(idx_html.exists())
            self.assertEqual(idx_html.name, "doc_tin.html")

            # Add a second day and verify rendering syncs full history back into the older dated HTML
            brief_2 = json.loads(json.dumps(brief))
            brief_2["date"] = "2026-12-18"
            (tmp_dir / "brief_2026-12-18.json").write_text(json.dumps(brief_2, ensure_ascii=False), encoding="utf-8")
            render_html(date_str="2026-12-18", data_dir=tmp_dir)
            old_day_html = (tmp_dir / "brief_2026-12-16.html").read_text(encoding="utf-8")
            self.assertIn("2026-12-18", old_day_html)
            self.assertNotIn("</script><script>alert(1)", html_content)
            self.assertIn("<\\/script>", html_content)

            md_path = export_obsidian_markdown(brief, obsidian_dir=obs_dir, data_dir=tmp_dir)
            self.assertTrue(md_path.exists())
            self.assertEqual(md_path.relative_to(obs_dir).as_posix(), "01 - Nhật ký theo ngày/2026/2026-12/2026-12-16 - Tech Brief.md")
            self.assertIn("auto_generated: true", md_path.read_text(encoding="utf-8"))
            self.assertTrue((obs_dir / "00 - Trung tâm Bản tin Công nghệ (MOC).md").exists())
            self.assertTrue((obs_dir / "00 - Kho Bản tin Công nghệ.base").exists())
            self.assertTrue((obs_dir / "02 - Lưu trữ theo Chuyên mục" / "Edge AI & TinyML - NPU.md").exists())

            md_path.write_text("# My manual note\nDo not overwrite", encoding="utf-8")
            with self.assertRaises(RuntimeError):
                export_obsidian_markdown(brief, obsidian_dir=obs_dir, data_dir=tmp_dir)

    def test_per_source_cap_enforced_even_when_below_total_quota(self) -> None:
        now = datetime(2026, 12, 18, 12, 0, tzinfo=timezone.utc)
        raw = []
        for i in range(10):
            raw.append({
                "title": f"llama.cpp build b1340{i}",
                "url": f"https://github.com/ggml-org/llama.cpp/releases/tag/b1340{i}",
                "discussion_url": "",
                "source_id": "gh_llamacpp",
                "source": "llama.cpp Releases",
                "domain": "edge_ai",
                "tier": "primary",
                "published_at": (now - timedelta(minutes=i * 15)).isoformat(),
                "summary": "Build notes.",
                "community_score": 0,
            })
        for i in range(6):
            raw.append({
                "title": f"HN AI Thread {i}",
                "url": f"https://example.com/hn/{i}",
                "discussion_url": f"https://news.ycombinator.com/item?id={i}",
                "source_id": "hn_top",
                "source": "Hacker News",
                "domain": "ai_core",
                "tier": "community",
                "published_at": (now - timedelta(hours=i)).isoformat(),
                "summary": "Discussion.",
                "community_score": 200,
            })

        cands, _, _ = build_candidates(raw, [], {}, now_utc=now)
        by_src = {}
        for it in cands["items"]:
            by_src[it["source_id"]] = by_src.get(it["source_id"], 0) + 1
        self.assertEqual(by_src.get("gh_llamacpp", 0), 1)
        self.assertEqual(by_src.get("hn_top", 0), 3)


if __name__ == "__main__":
    unittest.main()

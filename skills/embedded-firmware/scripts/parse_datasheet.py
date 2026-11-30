#!/usr/bin/env python3
"""
Datasheet PDF Parser & Specification Extractor.
Extracts technical specifications, pinout tables, and electrical ratings with exact page citations.
Part of embedded-firmware-v2.0 Skill for Google Antigravity IDE.
"""

import sys
import re
import json
import argparse
from pathlib import Path

try:
    import pypdf
    HAS_PYPDF = True
except ImportError:
    HAS_PYPDF = False


DEFAULT_HARDWARE_SECTIONS = [
    "pin description",
    "pin configuration",
    "pinout",
    "absolute maximum ratings",
    "recommended operating conditions",
    "electrical characteristics",
    "dc characteristics",
    "clock",
    "oscillator",
    "memory map",
    "register map"
]


def extract_pdf_content(pdf_path: Path, max_pages: int = 150) -> list:
    """Extracts text per page from PDF using pypdf."""
    if not HAS_PYPDF:
        raise RuntimeError("pypdf is required for PDF parsing. Please install with: pip install pypdf")

    pages_data = []
    reader = pypdf.PdfReader(str(pdf_path))
    total_pages = min(len(reader.pages), max_pages)

    for idx in range(total_pages):
        page = reader.pages[idx]
        text = page.extract_text() or ""
        pages_data.append({
            "page_number": idx + 1,
            "text": text
        })

    return pages_data


def search_datasheet_sections(pages_data: list, keywords: list) -> dict:
    """Finds pages matching technical embedded hardware keywords."""
    findings = {kw: [] for kw in keywords}

    for p in pages_data:
        p_num = p["page_number"]
        text_lower = p["text"].lower()

        for kw in keywords:
            if kw in text_lower:
                # Extract excerpt around keyword
                idx = text_lower.find(kw)
                start = max(0, idx - 100)
                end = min(len(p["text"]), idx + 400)
                snippet = p["text"][start:end].replace("\n", " ").strip()

                findings[kw].append({
                    "page": p_num,
                    "excerpt": snippet
                })

    return findings


def main():
    parser = argparse.ArgumentParser(description="Extract hardware specs from PDF datasheets.")
    parser.add_argument("pdf_path", help="Path to component datasheet PDF.")
    parser.add_argument("--query", "-q", default=None, help="Specific search keyword (e.g. 'I2C', 'GPIO17', 'PLL').")
    parser.add_argument("--output", "-o", default=None, help="Output file path (JSON).")
    args = parser.parse_args()

    pdf_file = Path(args.pdf_path)
    if not pdf_file.exists():
        print(f"Error: PDF file '{pdf_file}' not found.", file=sys.stderr)
        sys.exit(1)

    if not HAS_PYPDF:
        print("Error: pypdf library is not installed. Install via 'pip install pypdf'.", file=sys.stderr)
        sys.exit(1)

    try:
        pages = extract_pdf_content(pdf_file)
        keywords = [args.query.lower()] if args.query else DEFAULT_HARDWARE_SECTIONS
        results = {
            "document": pdf_file.name,
            "total_pages_scanned": len(pages),
            "matches": search_datasheet_sections(pages, keywords)
        }

        # Filter out empty matches
        results["matches"] = {k: v for k, v in results["matches"].items() if v}

        out_json = json.dumps(results, indent=2, ensure_ascii=False)
        if args.output:
            out_file = Path(args.output)
            out_file.parent.mkdir(parents=True, exist_ok=True)
            out_file.write_text(out_json, encoding="utf-8")
            print(f"[OK] Extracted datasheet data saved to: {out_file}")
        else:
            print(out_json)

    except Exception as e:
        print(f"Error processing PDF: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()

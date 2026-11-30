"""
Academic PDF Auto-Translator v4.0 - Master CLI Orchestrator
Kiến trúc 2 nhánh thống nhất (Plan A + Plan B):
- Auto-Router: tự động phân tích PDF (số cột, mật độ công thức toán, số trang)
- Giai đoạn 1: Trích xuất & gộp từ điển thuật ngữ chuyên sâu (Gemini + Custom Glossary)
- Giai đoạn 2A (Clean Doc Rebuilder): DOCX + Vector PDF mới (giáo trình dài, giữ bảng/ảnh/code)
- Giai đoạn 2B (Layout Engine): BabelDOC / pdf2zh giữ nguyên layout 2 cột & công thức toán
- Giai đoạn 3: Kiểm định tự động chất lượng bản dịch (PASS / WARN / FAIL)
"""

import re
import sys
import json
import argparse
import subprocess
from pathlib import Path

SKILL_SCRIPTS_DIR = Path(__file__).resolve().parent
SKILL_ROOT_DIR = SKILL_SCRIPTS_DIR.parent
if str(SKILL_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SKILL_SCRIPTS_DIR))

from pdf_analyzer import analyze_pdf, configure_utf8_stdio
from extract_glossary import load_glossary_file, merge_glossaries, parse_pages_arg
from validator import validate_translation_output, format_validation_report


def load_extend_preferences() -> dict:
    """Đọc cấu hình ưu tiên từ EXTEND.md (dự án trước, global sau) không cần pyyaml."""
    candidates = [
        Path.cwd() / ".agents" / "academic-pdf-translator" / "EXTEND.md",
        SKILL_ROOT_DIR / "EXTEND.md",
    ]
    prefs: dict = {"glossary": []}
    target = next((p for p in candidates if p.exists()), None)
    if not target:
        return prefs

    print(f"⚙️ Đọc tùy chọn cá nhân từ: {target}")
    text = target.read_text(encoding="utf-8", errors="replace")
    # Hỗ trợ YAML frontmatter hoặc key: value đơn giản
    in_glossary = False
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or line == "---":
            continue
        if line.startswith("glossary:"):
            in_glossary = True
            continue
        if in_glossary:
            if line.startswith("-") and ":" in line:
                # Dạng: - Kernel: Nhân hệ điều hành
                pair = line[1:].strip()
                k, v = pair.split(":", 1)
                k, v = k.strip().strip('"').strip("'"), v.strip().strip('"').strip("'")
                if k and v:
                    tgt = v if "(" in v else f"{k} ({v})"
                    prefs["glossary"].append({"src": k, "tgt": tgt, "vi": v})
                continue
            elif ":" in line and not line.startswith(" "):
                in_glossary = False
        if ":" in line:
            k, v = line.split(":", 1)
            k = k.strip().lower().replace("-", "_")
            v = v.strip().strip('"').strip("'")
            if k in ("engine", "mode", "service", "glossary_mode", "lang_in", "lang_out", "model", "layout_backend"):
                prefs[k] = v
    return prefs


def _prepare_glossary(
    pdf_path: Path,
    out_dir: Path,
    args,
    prefs: dict,
) -> Path | None:
    """Chuẩn bị tệp từ điển cuối cùng (có sẵn / Gemini trích mới / gộp với custom)."""
    glossary_json = out_dir / f"{pdf_path.stem}_glossary.json"
    if not glossary_json.exists() and (out_dir / "glossary.json").exists() and not args.subject:
        glossary_json = out_dir / "glossary.json"

    custom_path = Path(args.glossary).resolve() if args.glossary else None
    if custom_path and not custom_path.exists():
        print(f"⚠️ Không tìm thấy tệp từ điển tùy chỉnh: {custom_path}")
        custom_path = None

    if not args.skip_glossary and not glossary_json.exists():
        print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        print("📌 [GIAI ĐOẠN 1] TRÍCH XUẤT THUẬT NGỮ CƠ CHẾ CHUYÊN SÂU")
        print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        cmd = [
            sys.executable,
            str(SKILL_SCRIPTS_DIR / "extract_glossary.py"),
            "--pdf", str(pdf_path),
            "--out", str(glossary_json),
            "--subject", args.subject,
        ]
        if args.pages:
            cmd.extend(["--pages", args.pages])
        if args.model:
            cmd.extend(["--model", args.model])
        if custom_path:
            cmd.extend(["--merge-glossary", str(custom_path)])
        res = subprocess.run(cmd)
        if res.returncode != 0:
            print("⚠️ Bước trích xuất Gemini gặp lỗi; kiểm tra từ điển tùy chỉnh/dự phòng.")
    elif glossary_json.exists():
        print(f"✅ [GIAI ĐOẠN 1] Dùng từ điển có sẵn: {glossary_json}")

    # Gộp thêm EXTEND.md glossary hoặc --glossary nếu có
    extra_items = list(prefs.get("glossary", []))
    if custom_path:
        extra_items.extend(load_glossary_file(custom_path))

    if extra_items:
        base_items = load_glossary_file(glossary_json) if glossary_json.exists() else []
        merged = merge_glossaries(base_items, extra_items)
        payload = {"field": args.subject or "Technical", "glossary": merged}
        glossary_json.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"   -> Đã gộp thêm từ điển tùy chỉnh (tổng: {len(merged)} thuật ngữ).")

    return glossary_json if glossary_json.exists() else None


def main():
    configure_utf8_stdio()
    parser = argparse.ArgumentParser(
        description="Academic PDF Auto-Translator v4.0 (Dual-Engine: Clean Doc Rebuilder + BabelDOC/pdf2zh)"
    )
    # Tham số tương thích v3.0
    parser.add_argument("--pdf", required=True, help="Đường dẫn file PDF cần dịch")
    parser.add_argument("--pages", default="", help="Phạm vi trang (vd: '1-10', '1-48')")
    parser.add_argument("--subject", default="", help="Gợi ý chuyên ngành")
    parser.add_argument("--title", default="", help="Tên sách in trên trang bìa (nhánh Rebuilder)")
    parser.add_argument("--subtitle", default="", help="Phụ đề trang bìa (nhánh Rebuilder)")
    parser.add_argument("--service", default="", choices=["", "bing", "google", "gemini", "ollama"], help="Dịch vụ dịch")
    parser.add_argument("--threads", type=int, default=3, help="Số luồng dịch song song (mặc định: 3)")
    parser.add_argument("--outdir", default="", help="Thư mục xuất file")
    parser.add_argument("--skip-glossary", action="store_true", help="Bỏ qua bước AI bóc tách từ điển")

    # Tham số mới v4.0
    parser.add_argument("--engine", default="", choices=["", "auto", "rebuilder", "layout"], help="Chọn nhánh engine")
    parser.add_argument("--mode", default="", choices=["", "fast", "academic", "refined"], help="Chế độ dịch")
    parser.add_argument("--lang-in", default="", help="Ngôn ngữ nguồn (mặc định: en)")
    parser.add_argument("--lang-out", default="", help="Ngôn ngữ đích (mặc định: vi)")
    parser.add_argument("--glossary", default="", help="Đường dẫn từ điển JSON/CSV tùy chỉnh")
    parser.add_argument("--glossary-mode", default="", choices=["", "first", "all"], help="Chú giải lần đầu hay mọi lần")
    parser.add_argument("--model", default="", help="Model cho Gemini/Ollama")
    parser.add_argument("--no-cache", action="store_true", help="Bỏ qua cache dịch thuật")
    parser.add_argument("--keep-dual", action="store_true", help="Giữ thêm bản PDF song ngữ (nhánh layout)")
    parser.add_argument(
        "--layout-backend",
        default="",
        choices=["", "pdf2zh-babeldoc", "pdf2zh", "babeldoc"],
        help="Backend cho nhánh layout (mặc định: pdf2zh-babeldoc)",
    )
    parser.add_argument("--analyze-only", action="store_true", help="Chỉ phân tích cấu trúc PDF và đề xuất nhánh")
    args = parser.parse_args()

    pdf_path = Path(args.pdf).resolve()
    if not pdf_path.exists():
        print(f"❌ Không tìm thấy tệp: {pdf_path}")
        sys.exit(1)

    prefs = load_extend_preferences()
    mode = args.mode or prefs.get("mode") or "fast"
    engine_pref = args.engine or prefs.get("engine") or "auto"
    lang_in = args.lang_in or prefs.get("lang_in") or "en"
    lang_out = args.lang_out or prefs.get("lang_out") or "vi"
    glossary_mode = args.glossary_mode or prefs.get("glossary_mode") or "first"
    model = args.model or prefs.get("model") or ""
    layout_backend = args.layout_backend or prefs.get("layout_backend") or "pdf2zh-babeldoc"

    if args.service:
        service = args.service
    elif prefs.get("service"):
        service = prefs["service"]
    elif mode in ("academic", "refined"):
        service = "gemini"
    else:
        service = "bing"

    page_indices = parse_pages_arg(args.pages)

    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print("🧭 [AUTO-ROUTER] PHÂN TÍCH CẤU TRÚC PDF")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    profile = analyze_pdf(pdf_path, pages=page_indices)
    selected_engine = profile["recommended_engine"] if engine_pref == "auto" else engine_pref
    print(f"   - Tổng trang: {profile['total_pages']} | Chọn dịch: {profile['selected_pages']} trang")
    print(f"   - Tỷ lệ 2 cột: {profile['two_column_ratio']:.0%} | Mật độ toán: {profile['math_density']:.1%} | Scan: {profile['scanned_ratio']:.0%}")
    print(f"   - Đề xuất: {profile['recommended_engine']} -> Thực thi: {selected_engine} (mode={mode}, service={service})")
    for r in profile.get("reasons", []):
        print(f"   - Lý do: {r}")

    if args.analyze_only:
        print(json.dumps(profile, ensure_ascii=False, indent=2))
        return

    out_dir = Path(args.outdir).resolve() if args.outdir else pdf_path.parent
    out_dir.mkdir(parents=True, exist_ok=True)
    glossary_json = _prepare_glossary(pdf_path, out_dir, args, prefs)

    docx_file: Path | None = None
    pdf_file: Path | None = None
    stats: dict | None = None

    if selected_engine == "layout":
        print("\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        print(f"🔬 [GIAI ĐOẠN 2B] DỊCH GIỮ NGUYÊN LAYOUT & CÔNG THỨC ({layout_backend})")
        print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        from layout_engine import run_layout_translation

        vfont_pattern = ""
        if profile.get("type3_ratio", 0.0) >= 0.03:
            vfont_pattern = (
                r"(CM[^R]|MS.M|XY|MT|BL|RM|EU|LA|RS|LINE|LCIRCLE|TeX-|rsfs|"
                r"txsy|wasy|stmary|.*Mono|.*Code|.*Sym|.*Math|Unnamed-T3|unknown)"
            )

        res = run_layout_translation(
            pdf_path=pdf_path,
            out_dir=out_dir,
            pages_str=args.pages,
            service=service,
            threads=args.threads,
            lang_in=lang_in,
            lang_out=lang_out,
            glossary_path=glossary_json,
            backend=layout_backend,
            keep_dual=args.keep_dual,
            ignore_cache=args.no_cache,
            model=model or None,
            vfont=vfont_pattern,
        )
        if not res["ok"]:
            print(f"❌ Layout Engine thất bại: {res['error']}")
            sys.exit(1)
        pdf_file = res["pdf_path"]
        if res.get("dual_path"):
            print(f"   👉 Tệp PDF song ngữ bổ sung: {res['dual_path']}")
    else:
        print("\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        print("🚀 [GIAI ĐOẠN 2A] CLEAN DOCUMENT REBUILDER (WORD & VECTOR PDF)")
        print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        from pdf_extractor import extract_pdf_structure
        from doc_rebuilder import translate_structured_elements, build_docx_and_pdf

        img_dir = out_dir / f"extracted_figures_{pdf_path.stem}"
        out_docx = out_dir / f"{pdf_path.stem}_TiengViet.docx"

        print(f"📖 Đang trích xuất cấu trúc PDF: {pdf_path.name}...")
        elements = extract_pdf_structure(pdf_path, pages=page_indices, img_dir=img_dir)
        print(f"   -> Đã bóc tách {len(elements)} khối thành phần.")

        translated, stats = translate_structured_elements(
            elements,
            glossary_path=glossary_json,
            service=service,
            num_workers=args.threads,
            lang_in=lang_in,
            lang_out=lang_out,
            glossary_mode=glossary_mode,
            model=model or None,
            use_cache=not args.no_cache,
            cache_path=out_dir / ".translator_cache.sqlite",
        )

        book_title = args.title if args.title else pdf_path.stem.replace("_", " ").upper()
        page_label = len(page_indices) if page_indices else profile["total_pages"]
        book_subtitle = args.subtitle if args.subtitle else (
            f"Bản Dịch Học Thuật Tiếng Việt - Khóa Thuật Ngữ Chuyên Ngành ({page_label} trang)"
        )

        docx_file, pdf_file = build_docx_and_pdf(
            translated,
            out_docx=out_docx,
            book_title=book_title,
            chapter_subtitle=book_subtitle,
            glossary_path=glossary_json,
        )

    # Giai đoạn 3: Kiểm định chất lượng tự động
    report = validate_translation_output(
        docx_path=docx_file,
        pdf_path=pdf_file,
        stats=stats,
        expected_pages=profile["selected_pages"],
        lang_out=lang_out,
    )
    print("\n" + format_validation_report(report))

    print("\n🎉 [TỔNG KẾT ĐẦU RA]")
    if docx_file and docx_file.exists():
        print(f"   👉 Tệp Word (tự do chỉnh sửa): {docx_file}")
    if pdf_file and pdf_file.exists():
        print(f"   👉 Tệp PDF In ấn: {pdf_file}")
    if glossary_json and glossary_json.exists():
        print(f"   👉 Từ điển đối soát: {glossary_json.with_suffix('.csv')}")

    if report["verdict"] == "FAIL":
        sys.exit(2)


if __name__ == "__main__":
    main()

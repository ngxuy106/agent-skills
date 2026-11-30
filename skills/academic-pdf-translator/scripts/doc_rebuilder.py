"""
Academic PDF Translator v4.0 - Module 2A: Clean Document Rebuilder (Word & Vector PDF)
Tái tạo tài liệu Word (.docx) và PDF vector mới hoàn chỉnh từ cấu trúc PDF:
- Mở ngoặc thuật ngữ song ngữ ở lần xuất hiện đầu mỗi chương (--glossary-mode first|all)
- Bảo vệ biểu thức toán nội dòng và đoạn mã code nội dòng trước khi dịch
- Cache SQLite + hỗ trợ Bing, Google, Gemini, Ollama
- Dựng bảng biểu Word thật, giữ công thức/hình ảnh, thêm phụ lục từ điển
- Xuất PDF qua Word COM hoặc LibreOffice headless fallback
"""

import os
import re
import sys
import json
import shutil
import subprocess
from datetime import datetime
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

SKILL_SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SKILL_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SKILL_SCRIPTS_DIR))

_RA_CANDIDATES = [
    SKILL_SCRIPTS_DIR.parents[1] / "report-architect" / "scripts",
    Path.home() / ".gemini" / "config" / "skills" / "report-architect" / "scripts",
]
for _cand in _RA_CANDIDATES:
    if _cand.exists() and str(_cand) not in sys.path:
        sys.path.insert(0, str(_cand))
        break

from docx_builder import (
    ReportBuilder,
    COLOR_PRIMARY,
    COLOR_SECONDARY,
    COLOR_TEXT,
    set_cell_background,
    set_cell_margins,
)
from pdf_exporter import convert_docx_to_pdf
from pdf_extractor import extract_pdf_structure  # re-exported for backwards compat
from translation_cache import TranslationCache, create_translator

INLINE_CODE_RE = re.compile(
    r"`[^`\n]+`"
    r"|(?<!\w)(?:/[A-Za-z0-9_.\-]+){2,}"
    r"|\b[a-z][a-z0-9_]*_[a-z0-9_]+\([^\)]*\)"
    r"|\b[a-z][a-z0-9_]*_[a-z0-9_]+\b"
)

INLINE_MATH_RE = re.compile(
    r"\$[^$\n]+\$"
    r"|\bO\([^)\n]{1,30}\)"
    r"|(?:[A-Za-z][A-Za-z0-9_]{0,4}\s*=\s*[A-Za-z0-9_+\-*/^()²³√α-ωΑ-Ω]+)"
    r"|(?:[∑∫∏√∞≈≠≤≥±∂∇∈∉⊂⊆∪∩→⇒⇔∀∃](?:\s*[A-Za-z0-9_+\-*/^()=<>]+)?)"
    r"|(?:[A-Za-z0-9_()]*[α-ωΑ-Ω²³∑∫∏√∞≈≠≤≥±∂∇∈∉⊂⊆∪∩→⇒⇔∀∃][A-Za-z0-9_()+\-*/^=<>²³]*)"
)


def _load_glossary(glossary_path: Path | None) -> tuple[list[dict], str]:
    """Đọc danh sách thuật ngữ và sinh hash phục vụ cache."""
    if not glossary_path or not glossary_path.exists():
        return [], "noglossary"
    data = json.loads(glossary_path.read_text(encoding="utf-8"))
    raw = data.get("glossary", data if isinstance(data, list) else [])
    items = []
    for item in raw:
        src = str(item.get("src", "")).strip()
        tgt = str(item.get("tgt", "")).strip()
        vi = str(item.get("vi", "")).strip()
        if not src or not tgt:
            continue
        if not vi:
            if "(" in tgt and tgt.endswith(")"):
                vi = tgt.split("(", 1)[1][:-1].strip()
            else:
                vi = tgt
        items.append({"src": src, "tgt": tgt, "vi": vi})
    items.sort(key=lambda x: len(x["src"]), reverse=True)
    glossary_hash = TranslationCache.hash_text(
        json.dumps(items, ensure_ascii=False, sort_keys=True)
    )[:16]
    return items, glossary_hash


def mask_terms_and_protected(
    text: str,
    sorted_terms: list[dict],
    glossary_mode: str = "first",
    seen_terms: set[str] | None = None,
) -> tuple[str, dict]:
    """Bảo vệ inline code, inline math và thuật ngữ từ điển trước khi dịch máy."""
    if not text or not text.strip():
        return text, {"gloss": {}, "math": {}, "code": {}}

    code_map: dict[int, str] = {}
    math_map: dict[int, str] = {}
    gloss_map: dict[int, str] = {}
    processed = text

    def _sub_code(m: re.Match) -> str:
        idx = len(code_map)
        code_map[idx] = m.group(0)
        return f"__CODE_{idx}__"

    processed = INLINE_CODE_RE.sub(_sub_code, processed)

    def _sub_math(m: re.Match) -> str:
        val = m.group(0).strip()
        if not val or "__CODE_" in val:
            return m.group(0)
        idx = len(math_map)
        math_map[idx] = val
        lead = " " if m.group(0).startswith(" ") else ""
        trail = " " if m.group(0).endswith(" ") else ""
        return f"{lead}__MATH_{idx}__{trail}"

    processed = INLINE_MATH_RE.sub(_sub_math, processed)

    for idx, term in enumerate(sorted_terms):
        src = term["src"]
        pattern = re.compile(
            r"(?<!\w)" + re.escape(src) + r"(?:s|es)?(?!\w)", re.IGNORECASE
        )
        if not pattern.search(processed):
            continue
        token = f"__GLOSS_{idx}__"

        def _replace_term(m: re.Match, _term=term, _token=token) -> str:
            key = _term["src"].lower()
            if glossary_mode == "all":
                rep = _term["tgt"]
            else:
                if seen_terms is not None and key not in seen_terms:
                    seen_terms.add(key)
                    rep = _term["tgt"]
                else:
                    rep = _term["vi"] or _term["src"]
            # Lưu lại giá trị đích thực tế cho lần thay thế này
            sub_idx = len(gloss_map)
            sub_tok = f"__GLOSS_{idx}_{sub_idx}__"
            gloss_map[f"{idx}_{sub_idx}"] = rep
            return sub_tok

        processed = pattern.sub(_replace_term, processed)

    return processed, {"gloss": gloss_map, "math": math_map, "code": code_map}


def _polish_academic_vietnamese(text: str) -> str:
    """Chuẩn hóa một số cụm từ toán học/thuật toán phổ biến sau dịch máy."""
    res = re.sub(
        r"\bcuộc gọi\s+(đệ quy|tại gốc|hàm|thủ tục|con|[A-Z]{2,}(?:-[A-Z0-9]+)*)",
        r"lời gọi \1",
        text,
        flags=re.IGNORECASE,
    )
    res = re.sub(
        r"\bthuật ngữ\s+([A-Za-z]\s*\([^\)]{1,18}\))",
        r"số hạng \1",
        res,
        flags=re.IGNORECASE,
    )
    res = re.sub(r"\bkhông cắt giảm\b", "không cắt", res, flags=re.IGNORECASE)
    return res


def unmask_all(translated: str, placeholders: dict) -> str:
    """Khôi phục các token thuật ngữ, công thức và mã nguồn sau khi dịch."""
    res = translated
    for k, val in placeholders.get("gloss", {}).items():
        pat = re.compile(r"__\s*GLOSS\s*_\s*" + re.escape(str(k)).replace("_", r"\s*_\s*") + r"\s*__", re.IGNORECASE)
        res = pat.sub(lambda _: val, res)
    for idx, val in placeholders.get("math", {}).items():
        pat = re.compile(rf"__\s*MATH\s*_\s*{idx}\s*__", re.IGNORECASE)
        res = pat.sub(lambda _: val, res)
    for idx, val in placeholders.get("code", {}).items():
        pat = re.compile(rf"__\s*CODE\s*_\s*{idx}\s*__", re.IGNORECASE)
        res = pat.sub(lambda _: val, res)
    return res


def translate_structured_elements(
    elements: list[dict],
    glossary_path: Path | None,
    service: str = "bing",
    num_workers: int = 3,
    lang_in: str = "en",
    lang_out: str = "vi",
    glossary_mode: str = "first",
    model: str | None = None,
    use_cache: bool = True,
    cache_path: Path | None = None,
    translator_factory=None,
) -> tuple[list[dict], dict]:
    """Dịch các khối văn bản, bảng biểu và chú thích hình ảnh với cache & bảo vệ thuật ngữ."""
    sorted_terms, glossary_hash = _load_glossary(glossary_path)
    print(f"📚 Áp dụng {len(sorted_terms)} thuật ngữ chuyên ngành (chế độ: {glossary_mode}).")

    factory = translator_factory or create_translator
    workers = 1 if service == "gemini" else max(1, min(num_workers, 4))
    translators = [
        factory(service=service, lang_in=lang_in, lang_out=lang_out, model=model)
        for _ in range(workers)
    ]

    # Chuẩn bị danh sách đơn vị cần dịch theo đúng thứ tự chương để glossary_mode='first' chính xác
    units: list[dict] = []
    seen_terms: set[str] = set()

    def _enqueue(target_ref: tuple, raw_text: str, track_seen: bool = True):
        if not raw_text or not raw_text.strip():
            return
        masked, pl = mask_terms_and_protected(
            raw_text,
            sorted_terms,
            glossary_mode=glossary_mode,
            seen_terms=(seen_terms if track_seen else None),
        )
        units.append(
            {
                "ref": target_ref,
                "raw": raw_text,
                "masked": masked,
                "pl": pl,
            }
        )

    for idx, elem in enumerate(elements):
        etype = elem.get("type")
        if etype == "chapter_title":
            seen_terms.clear()
            _enqueue(("text", idx), elem.get("text", ""), track_seen=False)
        elif etype in ("heading_1", "heading_2", "heading_3"):
            _enqueue(("text", idx), elem.get("text", ""), track_seen=False)
        elif etype in ("paragraph", "bullet"):
            _enqueue(("text", idx), elem.get("text", ""), track_seen=True)
        elif etype == "image":
            _enqueue(("caption", idx), elem.get("caption", ""))
        elif etype == "table":
            _enqueue(("caption", idx), elem.get("caption", ""))
            for c_idx, h_val in enumerate(elem.get("headers", [])):
                _enqueue(("table_hdr", idx, c_idx), str(h_val))
            for r_idx, row in enumerate(elem.get("rows", [])):
                for c_idx, cell_val in enumerate(row):
                    _enqueue(("table_cell", idx, r_idx, c_idx), str(cell_val))

    total = len(units)
    cache = None
    if use_cache:
        db_file = cache_path or (
            (glossary_path.parent if glossary_path else Path.cwd()) / ".translator_cache.sqlite"
        )
        cache = TranslationCache(db_file)

    stats = {
        "total_units": total,
        "cache_hits": 0,
        "translated_ok": 0,
        "fallback_untranslated": 0,
    }

    translated_unit_texts: dict[int, str] = {}
    pending_indices: list[int] = []

    try:
        for u_idx, u in enumerate(units):
            c_key = TranslationCache.make_key(
                u["masked"], glossary_hash, service, lang_in, lang_out
            )
            u["cache_key"] = c_key
            if cache is not None:
                hit = cache.get(c_key)
                if hit is not None:
                    unmasked = unmask_all(hit, u["pl"])
                    translated_unit_texts[u_idx] = (
                        _polish_academic_vietnamese(unmasked)
                        if lang_out.lower().startswith("vi")
                        else unmasked
                    )
                    stats["cache_hits"] += 1
                    stats["translated_ok"] += 1
                    continue
            pending_indices.append(u_idx)

        print(
            f"🚀 Cần dịch {len(pending_indices)}/{total} đơn vị qua '{service}' "
            f"(cache hit: {stats['cache_hits']}, {workers} luồng)..."
        )

        DELIM = "\n\n===\n\n"
        batches: list[list[int]] = []
        curr_batch: list[int] = []
        curr_len = 0
        for u_idx in pending_indices:
            txt = units[u_idx]["masked"]
            if curr_batch and (curr_len + len(txt) > 850 or len(curr_batch) >= 5):
                batches.append(curr_batch)
                curr_batch = [u_idx]
                curr_len = len(txt)
            else:
                curr_batch.append(u_idx)
                curr_len += len(txt)
        if curr_batch:
            batches.append(curr_batch)

        def _process_batch(item: tuple[int, list[int]]):
            b_idx, batch = item
            tr = translators[b_idx % workers]
            masked_batch = [units[u_idx]["masked"] for u_idx in batch]
            batch_res: list[tuple[int, str, bool]] = []

            if len(batch) > 1:
                try:
                    raw_trans = tr.do_translate(DELIM.join(masked_batch))
                    parts = [p.strip() for p in raw_trans.split("===")]
                    if len(parts) == len(batch):
                        for u_idx, p_trans in zip(batch, parts):
                            batch_res.append((u_idx, p_trans, True))
                        return batch_res
                except Exception:
                    pass

            for u_idx in batch:
                m_txt = units[u_idx]["masked"]
                try:
                    r = tr.do_translate(m_txt)
                    batch_res.append((u_idx, r, True))
                except Exception:
                    batch_res.append((u_idx, units[u_idx]["raw"], False))
            return batch_res

        processed_cnt = 0
        with ThreadPoolExecutor(max_workers=workers) as pool:
            for res_list in pool.map(_process_batch, enumerate(batches)):
                for u_idx, trans_masked, ok in res_list:
                    u = units[u_idx]
                    if ok:
                        if cache is not None:
                            cache.set(
                                u["cache_key"],
                                TranslationCache.hash_text(u["masked"]),
                                service,
                                lang_in,
                                lang_out,
                                trans_masked,
                            )
                        unmasked = unmask_all(trans_masked, u["pl"])
                        translated_unit_texts[u_idx] = (
                            _polish_academic_vietnamese(unmasked)
                            if lang_out.lower().startswith("vi")
                            else unmasked
                        )
                        stats["translated_ok"] += 1
                    else:
                        translated_unit_texts[u_idx] = u["raw"]
                        stats["fallback_untranslated"] += 1
                    processed_cnt += 1
                if processed_cnt % 50 == 0 or processed_cnt >= len(pending_indices):
                    if pending_indices:
                        print(f"   - Đã xử lý {processed_cnt}/{len(pending_indices)} đơn vị mới...")
    finally:
        if cache is not None:
            cache.close()

    # Áp ngược kết quả về cấu trúc elements mới
    translated_elements = []
    for elem in elements:
        cloned = dict(elem)
        if elem.get("type") == "table":
            cloned["headers"] = list(elem.get("headers", []))
            cloned["rows"] = [list(r) for r in elem.get("rows", [])]
        translated_elements.append(cloned)

    for u_idx, u in enumerate(units):
        val = translated_unit_texts.get(u_idx, u["raw"])
        ref = u["ref"]
        kind, idx = ref[0], ref[1]
        if kind == "text":
            translated_elements[idx]["text"] = val
        elif kind == "caption":
            translated_elements[idx]["caption"] = val
        elif kind == "table_hdr":
            translated_elements[idx]["headers"][ref[2]] = val
        elif kind == "table_cell":
            translated_elements[idx]["rows"][ref[2]][ref[3]] = val

    return translated_elements, stats


def build_docx_and_pdf(
    translated_elements: list[dict],
    out_docx: Path,
    book_title: str = "TÀI LIỆU HỌC THUẬT TIẾNG VIỆT",
    chapter_subtitle: str = "Bản Dịch Học Thuật Tiếng Việt - Khóa Thuật Ngữ Chuyên Ngành",
    glossary_path: Path | None = None,
) -> tuple[Path, Path | None]:
    """Tạo tệp Word .docx chuẩn mực và xuất sang PDF vector (Word COM / LibreOffice)."""
    builder = ReportBuilder(font_name="Arial")
    current_date = datetime.now().strftime("%m/%Y")

    builder.add_cover_page(
        title=book_title,
        subtitle=chapter_subtitle,
        author="Bản dịch chuyên gia (Academic PDF Translator v4.0)",
        org="Tài liệu Học thuật & Kỹ thuật",
        date=current_date,
    )

    for elem in translated_elements:
        e_type = elem["type"]

        if e_type == "chapter_title":
            p = builder.doc.add_paragraph()
            p.paragraph_format.space_before = Pt(24)
            p.paragraph_format.space_after = Pt(14)
            p.paragraph_format.keep_with_next = True
            r = p.add_run(elem["text"].upper())
            r.font.name = builder.font_name
            r.font.size = Pt(20)
            r.font.bold = True
            r.font.color.rgb = COLOR_PRIMARY

        elif e_type == "heading_1":
            builder.add_heading_1(elem["text"])
        elif e_type == "heading_2":
            builder.add_heading_2(elem["text"])
        elif e_type == "heading_3":
            builder.add_heading_3(elem["text"])
        elif e_type == "paragraph":
            builder.add_paragraph(elem["text"])
        elif e_type == "bullet":
            builder.add_bullet(elem["text"])

        elif e_type == "code":
            tbl = builder.doc.add_table(rows=1, cols=1)
            cell = tbl.cell(0, 0)
            cell.width = Inches(6.27)
            set_cell_background(cell, "F8FAFC")
            set_cell_margins(cell, top=100, bottom=100, left=150, right=150)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.15
            r = p.add_run(elem["text"])
            r.font.name = "Consolas"
            r.font.size = Pt(9.0)
            r.font.color.rgb = RGBColor(30, 41, 59)
            builder.doc.add_paragraph().paragraph_format.space_after = Pt(4)

        elif e_type == "formula_image":
            img_path = elem.get("path", "")
            if img_path and os.path.exists(img_path):
                w_in = min(5.6, max(0.25, float(elem.get("width_pt", 200)) / 72.0))
                builder.add_image(img_path, width_inches=w_in, caption=None)

        elif e_type == "formula_text":
            p = builder.doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(6)
            r = p.add_run(elem["text"])
            r.font.name = "Cambria Math"
            r.font.size = Pt(10.5)
            r.font.color.rgb = COLOR_TEXT

        elif e_type == "table":
            headers = [str(h) for h in elem.get("headers", [])]
            ncols = len(headers)
            if ncols > 0:
                norm_rows = []
                for row in elem.get("rows", []):
                    fixed = [str(row[c]) if c < len(row) else "" for c in range(ncols)]
                    norm_rows.append(fixed)
                if elem.get("caption"):
                    p_cap = builder.doc.add_paragraph()
                    p_cap.paragraph_format.space_before = Pt(8)
                    p_cap.paragraph_format.space_after = Pt(3)
                    p_cap.paragraph_format.keep_with_next = True
                    r_cap = p_cap.add_run(elem["caption"])
                    r_cap.font.name = builder.font_name
                    r_cap.font.bold = True
                    r_cap.font.size = Pt(10)
                    r_cap.font.color.rgb = COLOR_SECONDARY
                builder.add_table(headers, norm_rows)

        elif e_type == "image":
            img_path = elem.get("path", "")
            if img_path and os.path.exists(img_path):
                w_in = (
                    min(5.8, max(1.2, float(elem["width_pt"]) / 72.0))
                    if elem.get("width_pt")
                    else 5.8
                )
                builder.add_image(img_path, width_inches=w_in, caption=None)
                cap_text = (elem.get("caption") or "").strip()
                if cap_text:
                    if not re.match(r"^(?:Hình|Figure|Fig\.|Bảng|Table|Sơ đồ)\b", cap_text, re.IGNORECASE):
                        cap_text = f"Hình: {cap_text}"
                    p_cap = builder.doc.add_paragraph()
                    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    p_cap.paragraph_format.space_after = Pt(8)
                    r_cap = p_cap.add_run(cap_text)
                    r_cap.font.name = builder.font_name
                    r_cap.font.italic = True
                    r_cap.font.size = Pt(9.5)
                    r_cap.font.color.rgb = COLOR_SECONDARY

    # Phụ lục từ điển thuật ngữ ở cuối tài liệu
    glossary_items, _ = _load_glossary(glossary_path)
    if glossary_items:
        builder.add_heading_1("Phụ lục: Bảng Thuật Ngữ Chuyên Ngành")
        rows = [[it["src"], it["tgt"]] for it in glossary_items]
        builder.add_table(["Thuật ngữ gốc", "Chú giải song ngữ"], rows, col_widths=[2.4, 3.87])

    out_docx.parent.mkdir(parents=True, exist_ok=True)
    builder.save(str(out_docx))
    print(f"✅ Đã tạo tệp Word thành công: {out_docx}")

    out_pdf = out_docx.with_suffix(".pdf")
    exported_pdf: Path | None = None
    try:
        print("🔄 Đang xuất tệp PDF vector qua Microsoft Word COM...")
        convert_docx_to_pdf(str(out_docx), str(out_pdf))
        exported_pdf = out_pdf
        print(f"🎉 Đã xuất bản tệp PDF Tiếng Việt hoàn hảo: {out_pdf}")
    except Exception as com_err:
        soffice = shutil.which("soffice")
        if soffice:
            try:
                print("🔄 Word COM không khả dụng, thử xuất PDF qua LibreOffice headless...")
                subprocess.run(
                    [soffice, "--headless", "--convert-to", "pdf", "--outdir", str(out_docx.parent), str(out_docx)],
                    check=True,
                    capture_output=True,
                    text=True,
                )
                if out_pdf.exists() and out_pdf.stat().st_size > 0:
                    exported_pdf = out_pdf
                    print(f"🎉 Đã xuất bản PDF qua LibreOffice: {out_pdf}")
            except Exception as lo_err:
                print(f"⚠️ LibreOffice export thất bại ({lo_err}). Tệp Word DOCX đã sẵn sàng.")
        else:
            print(f"⚠️ Chưa thể xuất Word COM sang PDF ({com_err}). Tệp Word DOCX đã sẵn sàng.")

    return out_docx, exported_pdf

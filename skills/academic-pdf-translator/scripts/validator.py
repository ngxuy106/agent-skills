"""
Academic PDF Translator v4.0 - Module 3: Post-Translation Quality Validator
Kiểm định tự động tệp đầu ra (.docx / .pdf): tính toàn vẹn tệp, token rò rỉ,
tỷ lệ đoạn bị fallback tiếng Anh, dấu tiếng Việt và số trang PDF.
"""

import re
from pathlib import Path

LEAKED_TOKEN_RE = re.compile(r"__\s*(?:GLOSS|MATH|CODE)\s*_\s*\d+(?:\s*_\s*\d+)?\s*__", re.IGNORECASE)
VI_DIACRITICS_RE = re.compile(
    r"[àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ"
    r"ÀÁẠẢÃÂẦẤẬẨẪĂẰẮẶẲẴÈÉẸẺẼÊỀẾỆỂỄÌÍỊỈĨÒÓỌỎÕÔỒỐỘỔỖƠỜỚỢỞỠÙÚỤỦŨƯỪỨỰỬỮỲÝỴỶỸĐ]"
)


def _extract_docx_text(docx_path: Path) -> str:
    from docx import Document
    doc = Document(str(docx_path))
    parts = [p.text for p in doc.paragraphs if p.text]
    for tbl in doc.tables:
        for row in tbl.rows:
            for cell in row.cells:
                if cell.text:
                    parts.append(cell.text)
    return "\n".join(parts)


def _extract_pdf_text_and_pages(pdf_path: Path) -> tuple[str, int]:
    import fitz
    doc = fitz.open(str(pdf_path))
    try:
        texts = [page.get_text() or "" for page in doc]
        return "\n".join(texts), len(doc)
    finally:
        doc.close()


def validate_translation_output(
    docx_path: Path | None = None,
    pdf_path: Path | None = None,
    stats: dict | None = None,
    expected_pages: int | None = None,
    lang_out: str = "vi",
) -> dict:
    """Kiểm định chất lượng bản dịch và trả về báo cáo PASS / WARN / FAIL."""
    has_docx = bool(docx_path and docx_path.exists() and docx_path.stat().st_size > 0)
    has_pdf = bool(pdf_path and pdf_path.exists() and pdf_path.stat().st_size > 0)

    issues: list[str] = []
    warnings: list[str] = []
    combined_text = ""
    pdf_pages = 0

    if not has_docx and not has_pdf:
        issues.append("Không có tệp đầu ra (.docx hoặc .pdf) hợp lệ.")

    if has_docx:
        try:
            combined_text += "\n" + _extract_docx_text(docx_path)
        except Exception as exc:
            issues.append(f"Lỗi đọc DOCX: {exc}")

    if has_pdf:
        try:
            pdf_txt, pdf_pages = _extract_pdf_text_and_pages(pdf_path)
            if not combined_text.strip():
                combined_text = pdf_txt
        except Exception as exc:
            issues.append(f"Lỗi đọc PDF: {exc}")
    elif has_docx:
        warnings.append("Chỉ có tệp DOCX (chưa xuất được PDF vector).")

    leaked_matches = LEAKED_TOKEN_RE.findall(combined_text)
    leaked_tokens = len(leaked_matches)
    if leaked_tokens > 0:
        issues.append(f"Phát hiện {leaked_tokens} placeholder chưa được giải mã ({leaked_matches[:3]}).")

    total_units = int((stats or {}).get("total_units", 0))
    fallback_cnt = int((stats or {}).get("fallback_untranslated", 0))
    fallback_rate = fallback_cnt / max(1, total_units) if total_units > 0 else 0.0
    if fallback_rate > 0.25:
        issues.append(f"Tỷ lệ khối bị lỗi fallback giữ nguyên gốc quá cao: {fallback_rate:.1%}.")
    elif fallback_cnt > 0:
        warnings.append(f"Có {fallback_cnt}/{total_units} khối bị lỗi mạng nên giữ nguyên văn bản gốc.")

    text_len = len(combined_text.strip())
    vi_chars = len(VI_DIACRITICS_RE.findall(combined_text))
    if lang_out.lower().startswith("vi") and text_len >= 120 and vi_chars == 0:
        issues.append("Không tìm thấy ký tự tiếng Việt có dấu trong tệp đầu ra.")

    double_caption_count = len(re.findall(r"\bHình:\s*Hình\b", combined_text, re.IGNORECASE))
    if double_caption_count > 0:
        warnings.append(f"Phát hiện {double_caption_count} chú thích bị lặp 'Hình: Hình'.")

    cmap_func_leaks = len(re.findall(r"\b[OTY]\s*\.\s*[a-z0-9,\s\-]{1,12}\s*/", combined_text))
    if cmap_func_leaks > 0:
        warnings.append(f"Phát hiện {cmap_func_leaks} biểu thức hàm chưa sửa CMap (kiểu 'T .n/').")

    if expected_pages and pdf_pages and abs(pdf_pages - expected_pages) > max(3, int(expected_pages * 0.6)):
        warnings.append(f"Số trang PDF đầu ra ({pdf_pages}) chênh lệch đáng kể so với bản gốc ({expected_pages}).")

    if issues:
        verdict = "FAIL"
    elif warnings:
        verdict = "WARN"
    else:
        verdict = "PASS"

    return {
        "verdict": verdict,
        "has_docx": has_docx,
        "has_pdf": has_pdf,
        "pdf_pages": pdf_pages,
        "leaked_tokens": leaked_tokens,
        "double_caption_count": double_caption_count,
        "cmap_func_leaks": cmap_func_leaks,
        "fallback_untranslated": fallback_cnt,
        "fallback_rate": round(fallback_rate, 4),
        "vi_diacritics_count": vi_chars,
        "issues": issues,
        "warnings": warnings,
    }


def format_validation_report(report: dict) -> str:
    """Định dạng bảng tóm tắt kiểm định để in ra terminal."""
    lines = [
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
        f"🛡️ [KIỂM ĐỊNH CHẤT LƯỢNG] KẾT QUẢ: {report['verdict']}",
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
        f"   - DOCX hợp lệ: {'Có' if report['has_docx'] else 'Không'} | PDF hợp lệ: {'Có' if report['has_pdf'] else 'Không'}"
        + (f" ({report['pdf_pages']} trang)" if report["pdf_pages"] else ""),
        f"   - Placeholder rò rỉ: {report['leaked_tokens']} | Lặp chú thích: {report.get('double_caption_count', 0)} | Sót CMap: {report.get('cmap_func_leaks', 0)} | Fallback gốc: {report['fallback_untranslated']} ({report['fallback_rate']:.1%})",
    ]
    for msg in report.get("issues", []):
        lines.append(f"   ❌ {msg}")
    for msg in report.get("warnings", []):
        lines.append(f"   ⚠️ {msg}")
    return "\n".join(lines)

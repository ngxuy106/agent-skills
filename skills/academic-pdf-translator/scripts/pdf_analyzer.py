"""
Academic PDF Translator v4.0 - Module: Fast PDF Auto-Router Profiler
Phân tích nhanh cấu trúc PDF (số cột, mật độ công thức toán, tỷ lệ trang scan)
để định tuyến tự động giữa nhánh Clean Document Rebuilder và Layout Engine.
"""

import sys
import re
import json
import argparse
from pathlib import Path
import fitz

MATH_FONT_RE = re.compile(
    r"cmmi|cmsy|cmex|cambria\s*math|stix|\bsymbol(?:mt)?\b|mtex|euclid|\bmath\b|msam|msbm|asana|latinmodern-math|xits|mt2|mtsy",
    re.IGNORECASE,
)
TYPE3_FONT_RE = re.compile(r"unnamed-t3|type3", re.IGNORECASE)

MATH_UNICODE_RE = re.compile(r"[∑∫∏√∞≈≠≤≥±∂∇∈∉⊂⊆∪∩→⇒⇔∀∃×÷∙⋅α-ωΑ-Ω]")
MATH_OP_RE = re.compile(r"[=<>+\-*/^_{}|]")


def configure_utf8_stdio():
    """Bảo đảm stdout/stderr không lỗi encoding trên Windows."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def sample_page_indices(
    total_pages: int, pages: list[int] | None = None, max_samples: int = 12
) -> list[int]:
    """Lấy mẫu trang phân bố đều trong phạm vi chỉ định (0-based)."""
    if total_pages <= 0:
        return []
    candidates = [p for p in pages if 0 <= p < total_pages] if pages is not None else list(range(total_pages))
    if not candidates:
        return []
    if len(candidates) <= max_samples:
        return candidates
    step = (len(candidates) - 1) / (max_samples - 1)
    sampled = []
    seen = set()
    for i in range(max_samples):
        idx = candidates[round(i * step)]
        if idx not in seen:
            seen.add(idx)
            sampled.append(idx)
    return sampled


def detect_two_column_page(page: fitz.Page) -> tuple[bool, float]:
    """Phát hiện trang bố cục 2 cột dựa trên phân bố khối văn bản vùng thân trang."""
    w = page.rect.width
    h = page.rect.height
    mid = w * 0.5
    if w <= 0 or h <= 0:
        return False, mid

    body_blocks = []
    for b in page.get_text("blocks"):
        if len(b) < 5 or (len(b) >= 7 and b[6] != 0):
            continue
        x0, y0, x1, y1, text = b[0], b[1], b[2], b[3], (b[4] or "").strip()
        if y0 > 0.08 * h and y1 < 0.92 * h and len(text) >= 20:
            body_blocks.append((x0, y0, x1, y1))

    if len(body_blocks) < 4:
        return False, mid

    left_count = 0
    right_count = 0
    for x0, _, x1, _ in body_blocks:
        bw = x1 - x0
        if bw < 0.52 * w and x1 <= mid + 0.03 * w:
            left_count += 1
        elif bw < 0.52 * w and x0 >= mid - 0.03 * w:
            right_count += 1

    is_two_col = (
        left_count >= 2
        and right_count >= 2
        and (left_count + right_count) >= 0.55 * len(body_blocks)
    )
    return is_two_col, mid


def _count_math_chars(font_name: str, text: str) -> int:
    """Ước lượng số ký tự toán học trong một span (tránh tính cả câu văn thường là toán)."""
    stripped = text.strip()
    if not stripped:
        return 0
    n = len(stripped)
    if MATH_FONT_RE.search(font_name or ""):
        return n
    unicode_hits = len(MATH_UNICODE_RE.findall(stripped))
    op_hits = len(MATH_OP_RE.findall(stripped))
    if unicode_hits >= 2 and n <= 45:
        return n
    if unicode_hits >= 1 or op_hits >= 3:
        alpha_chars = sum(c.isalpha() for c in stripped)
        if n <= 40 and alpha_chars <= n * 0.55:
            return n
        return min(n, unicode_hits * 4 + max(0, op_hits - 1) * 2)
    return 0


def analyze_pdf(pdf_path: Path, pages: list[int] | None = None) -> dict:
    """Phân tích cấu trúc PDF và đề xuất engine tối ưu ('rebuilder' hoặc 'layout')."""
    doc = fitz.open(str(pdf_path))
    try:
        total_pages = len(doc)
        selected = [p for p in pages if 0 <= p < total_pages] if pages is not None else list(range(total_pages))
        sampled = sample_page_indices(total_pages, selected, max_samples=12)

        two_col_pages = 0
        scanned_pages = 0
        total_chars = 0
        math_chars = 0
        type3_chars = 0

        for pno in sampled:
            page = doc[pno]
            is_two_col, _ = detect_two_column_page(page)
            if is_two_col:
                two_col_pages += 1

            page_chars = 0
            page_dict = page.get_text("dict")
            for block in page_dict.get("blocks", []):
                if block.get("type", 0) != 0:
                    continue
                for line in block.get("lines", []):
                    for span in line.get("spans", []):
                        txt = span.get("text", "")
                        n_chars = len(txt.strip())
                        if n_chars == 0:
                            continue
                        font_name = span.get("font", "")
                        page_chars += n_chars
                        total_chars += n_chars
                        math_chars += _count_math_chars(font_name, txt)
                        if TYPE3_FONT_RE.search(font_name):
                            type3_chars += n_chars

            if page_chars < 40:
                scanned_pages += 1

        n_sampled = max(1, len(sampled))
        two_column_ratio = round(two_col_pages / n_sampled, 4)
        math_density = round(math_chars / max(1, total_chars), 4)
        type3_ratio = round(type3_chars / max(1, total_chars), 4)
        scanned_ratio = round(scanned_pages / n_sampled, 4)
        selected_count = len(selected)

        reasons = []
        if math_density >= 0.12:
            recommended = "layout"
            reasons.append(f"Mật độ công thức toán cao ({math_density:.1%} >= 12%)")
        elif two_column_ratio >= 0.45 and math_density >= 0.04:
            recommended = "layout"
            reasons.append(
                f"Tài liệu 2 cột ({two_column_ratio:.0%}) kèm công thức toán ({math_density:.1%})"
            )
        elif two_column_ratio >= 0.60 and selected_count <= 40:
            recommended = "layout"
            reasons.append(
                f"Bài báo 2 cột ngắn/trung bình ({two_column_ratio:.0%} trang 2 cột, {selected_count} trang)"
            )
        else:
            recommended = "rebuilder"
            reasons.append(
                f"Phù hợp tái tạo DOCX/PDF sạch (2 cột: {two_column_ratio:.0%}, toán: {math_density:.1%}, {selected_count} trang)"
            )
            if type3_ratio >= 0.05:
                reasons.append(
                    f"Có font toán Type-3 tùy biến ({type3_ratio:.1%}): bật sửa CMap + cắt ảnh công thức khối"
                )

        if scanned_ratio >= 0.50:
            reasons.append(
                f"Cảnh báo: {scanned_ratio:.0%} trang mẫu rất ít text lớp vector (có thể là PDF scan)"
            )

        return {
            "pdf": str(pdf_path),
            "total_pages": total_pages,
            "selected_pages": selected_count,
            "sampled_pages": [p + 1 for p in sampled],
            "two_column_ratio": two_column_ratio,
            "math_density": math_density,
            "type3_ratio": type3_ratio,
            "scanned_ratio": scanned_ratio,
            "recommended_engine": recommended,
            "reasons": reasons,
        }
    finally:
        doc.close()


def _parse_pages(pages_str: str) -> list[int] | None:
    if not pages_str:
        return None
    res = []
    for part in pages_str.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            s, e = part.split("-", 1)
            res.extend(range(int(s) - 1, int(e)))
        else:
            res.append(int(part) - 1)
    return res


def main():
    configure_utf8_stdio()
    parser = argparse.ArgumentParser(description="Analyze PDF structure for Academic PDF Translator Auto-Router")
    parser.add_argument("--pdf", required=True, help="Đường dẫn file PDF")
    parser.add_argument("--pages", default="", help="Phạm vi trang (vd: 1-10)")
    args = parser.parse_args()

    pdf_path = Path(args.pdf).resolve()
    if not pdf_path.exists():
        print(json.dumps({"error": f"File not found: {pdf_path}"}, ensure_ascii=False))
        sys.exit(1)

    report = analyze_pdf(pdf_path, pages=_parse_pages(args.pages))
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

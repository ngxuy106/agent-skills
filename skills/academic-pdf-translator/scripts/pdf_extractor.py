"""
Academic PDF Translator v4.0 - Module: Generalized Structured PDF Extractor
Trích xuất cấu trúc PDF tổng quát (không phụ thuộc sách cứng):
- Header/Footer động xuyên trang
- Bố cục 2 cột theo reading order (top_full -> left_col -> right_col -> bottom_full)
- Phân cụm sơ đồ vector + ảnh raster embedded + bảng biểu cấu trúc
- Phát hiện code block qua font monospace & cú pháp đa ngôn ngữ
- Cô lập block công thức toán để chống hỏng khi dịch
"""

import re
import statistics
from pathlib import Path
import fitz

from pdf_analyzer import MATH_FONT_RE, MATH_UNICODE_RE, _count_math_chars, detect_two_column_page

TYPE3_FONT_RE = re.compile(r"unnamed-t3|type3", re.IGNORECASE)

MONO_FONT_RE = re.compile(
    r"courier|consolas|mono|menlo|inconsolata|cmtt|fira\s*code|source\s*code|jetbrains|fixed",
    re.IGNORECASE,
)

CODE_SYNTAX_RE = re.compile(
    r"^(?:\$\s+|>>>\s+|#include\b|import\s+\w+|from\s+\w+\s+import\b|def\s+\w+\(|class\s+\w+|fn\s+main|module\s+\w+|always\s*@|Listing\s+\d+)"
    r"|\bint\s+main\s*\(|\bstruct\s+\w+\s*\{",
    re.MULTILINE,
)

BULLET_PREFIX_RE = re.compile(
    r"^(?:[z•▪◦–—\uf0b7]|\*|\-)\s*\n?\s*|^(?:\(?\d+[\.\)]|\(?[a-z][\.\)])\s+"
)


def normalize_spaced_title(text: str) -> str:
    """Khử hiện tượng chữ tiêu đề bị dãn cách từng ký tự (vd: F I L E  I / O -> FILE I/O)."""
    parts = re.split(r"\s{2,}", text.strip())
    cleaned = []
    for p in parts:
        sub = p.strip().split()
        if len(sub) > 1 and all(len(w) == 1 for w in sub):
            cleaned.append("".join(sub))
        else:
            cleaned.append(p.strip())
    return " ".join(cleaned)


def _norm_header_text(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"\d+", "#", text.strip())).lower()


def detect_running_headers_footers(
    doc: fitz.Document, page_indices: list[int]
) -> set[str]:
    """Phát hiện tự động các mẫu header/footer lặp lại ở lề trên/dưới >= 2 trang."""
    if len(page_indices) < 2:
        return set()
    counts: dict[str, set[int]] = {}
    for pno in page_indices:
        if pno >= len(doc):
            continue
        page = doc[pno]
        h = page.rect.height
        for b in page.get_text("blocks"):
            if len(b) < 5 or (len(b) >= 7 and b[6] != 0):
                continue
            y0, y1, txt = b[1], b[3], (b[4] or "").strip()
            if not txt or len(txt) > 120:
                continue
            if y1 <= 0.10 * h or y0 >= 0.90 * h:
                norm = _norm_header_text(txt)
                counts.setdefault(norm, set()).add(pno)
    return {norm for norm, pages in counts.items() if len(pages) >= 2}


def is_running_header_footer(
    text: str, rect: fitz.Rect, page_height: float, running_patterns: set[str]
) -> bool:
    """Kiểm tra khối text có phải số trang hoặc running header/footer."""
    t = text.strip()
    if not t:
        return True
    in_margin = rect.y1 <= 0.11 * page_height or rect.y0 >= 0.89 * page_height
    if not in_margin:
        return False
    if re.match(r"^(?:page\s*)?\d{1,4}$", t, re.IGNORECASE):
        return True
    if _norm_header_text(t) in running_patterns:
        return True
    return False


def cluster_drawing_rects(
    drawings: list[dict], page_rect: fitz.Rect, pad: float = 10.0
) -> list[fitz.Rect]:
    """Phân cụm các nét vẽ vector gần nhau thành từng vùng sơ đồ độc lập."""
    pw, ph = page_rect.width, page_rect.height
    raw_items: list[tuple[fitz.Rect, int]] = []
    for d in drawings:
        r = d.get("rect")
        if r is None:
            continue
        rw, rh = r.width, r.height
        # Bỏ qua đường kẻ mảnh ngang/dọc đơn lẻ hoặc khung viền toàn trang
        if rw > 0.90 * pw and rh > 0.85 * ph:
            continue
        if (rh < 3.0 and rw > 0.4 * pw) or (rw < 3.0 and rh > 0.4 * ph):
            continue
        if rw < 1.0 and rh < 1.0:
            continue
        weight = max(1, len(d.get("items", [])))
        raw_items.append((fitz.Rect(r), weight))

    if sum(w for _, w in raw_items) < 6:
        return []

    clusters: list[list] = [[fitz.Rect(r), w] for r, w in raw_items]
    merged = True
    while merged:
        merged = False
        next_clusters: list[list] = []
        used = [False] * len(clusters)
        for i in range(len(clusters)):
            if used[i]:
                continue
            cur_rect, cur_cnt = fitz.Rect(clusters[i][0]), clusters[i][1]
            used[i] = True
            changed = True
            while changed:
                changed = False
                expanded = fitz.Rect(
                    cur_rect.x0 - pad,
                    cur_rect.y0 - pad,
                    cur_rect.x1 + pad,
                    cur_rect.y1 + pad,
                )
                for j in range(i + 1, len(clusters)):
                    if used[j]:
                        continue
                    if expanded.intersects(clusters[j][0]):
                        cur_rect |= clusters[j][0]
                        cur_cnt += clusters[j][1]
                        used[j] = True
                        changed = True
                        merged = True
            next_clusters.append([cur_rect, cur_cnt])
        clusters = next_clusters

    results = []
    for rect, count in clusters:
        if count >= 6 and rect.width >= 100 and rect.height >= 60:
            clipped = fitz.Rect(
                max(0, rect.x0 - 4),
                max(0, rect.y0 - 4),
                min(pw, rect.x1 + 4),
                min(ph, rect.y1 + 4),
            )
            results.append(clipped)
    return results


def _find_nearby_caption(
    text_blocks: list[dict],
    target_rect: fitz.Rect,
    prefix_re: re.Pattern,
    used_rects: list[fitz.Rect] | None = None,
    prefer: str = "below",
) -> str | None:
    """Tìm chú thích gần nhất theo hướng chuẩn (Figure dưới hình, Table trên bảng)."""
    used = used_rects or []

    def _is_used(rect: fitz.Rect) -> bool:
        return any(u == rect or u.contains(rect) for u in used)

    candidates_below = []
    candidates_above = []
    for blk in text_blocks:
        txt = blk["text"].strip()
        if not prefix_re.match(txt):
            continue
        b_rect = blk["rect"]
        if _is_used(b_rect):
            continue
        # Kiểm tra giao nhau hoặc gần nhau theo chiều ngang
        horiz_gap = max(0.0, max(b_rect.x0, target_rect.x0) - min(b_rect.x1, target_rect.x1))
        if horiz_gap > 120:
            continue
        if b_rect.y0 >= target_rect.y1 - 8:
            dist = max(0.0, b_rect.y0 - target_rect.y1)
            if dist <= 55:
                candidates_below.append((dist, blk))
        elif b_rect.y1 <= target_rect.y0 + 8:
            dist = max(0.0, target_rect.y0 - b_rect.y1)
            if dist <= 45:
                candidates_above.append((dist, blk))

    ordered = (
        sorted(candidates_below, key=lambda x: x[0]) + sorted(candidates_above, key=lambda x: x[0])
        if prefer == "below"
        else sorted(candidates_above, key=lambda x: x[0]) + sorted(candidates_below, key=lambda x: x[0])
    )
    if not ordered:
        return None
    chosen = ordered[0][1]
    if used_rects is not None:
        used_rects.append(chosen["rect"])
    return re.sub(r"\s+", " ", chosen["text"].strip())


_SHORT_MATH_WORDS = frozenset({"max", "min", "log", "mod", "for", "sin", "cos", "tan", "lim", "arg", "exp", "and"})


def _count_prose_words(text: str) -> int:
    """Đếm số từ văn xuôi tiếng Anh thực thụ (loại bỏ từ khóa toán học ngắn)."""
    words = re.findall(r"\b[A-Za-z]{4,}\b", text)
    return sum(1 for w in words if w.lower() not in _SHORT_MATH_WORDS)


def _repair_span_text(font_name: str, text: str) -> str:
    """Sửa lỗi ligature Times-Roman và bảng ký tự font toán Type-3 (CLRS)."""
    if not text:
        return text
    if TYPE3_FONT_RE.search(font_name or ""):
        res = (
            text.replace("\ue001\ue001\ue001", "...")
            .replace("\ue001", "·")
            .replace("\ue002", "-")
            .replace("\ue003", "-")
            .replace("\u0004", "-")
            .replace("\ue004", "≥")
            .replace("\u0005", "≥")
            .replace("\u0dc4", "≤")
            .replace("\u0152", "[")
            .replace("\u0001", "·")
        )
        res = re.sub(r"(?<![A-Za-z])D(?![A-Za-z])", "=", res)
        res = re.sub(r"(?<![A-Za-z])C(?![A-Za-z])", "+", res)
        res = re.sub(r"(?<![A-Za-z])W(?![A-Za-z])", ":", res)
        return res
    res = text.replace("\u00fb", "fi").replace("\u00fc", "fl")
    if "nvgaxr" in (font_name or "").lower():
        res = re.sub(r"(?<=[A-Za-z\)])4(?=[A-Za-z])", " — ", res)
    return res


def _repair_clrs_line_text(line_text: str) -> str:
    """Chuẩn hóa ngoặc kép, dấu ba chấm, dấu ngoặc vuông và lời gọi hàm kiểu CLRS."""
    res = re.sub(r":\s*:\s*:", "...", line_text)
    res = re.sub(r"·\s*·\s*·", "...", res)
    res = re.sub(r"<([A-Za-z][^<=>\n]{1,40})=", r"“\1”", res)
    res = re.sub(r"\[([^\[\]]{1,25})c\b", r"[\1]", res)
    res = re.sub(
        r"\b([A-Z]{2,}(?:-[A-Z0-9]+)+|[OTYfgh])\s*\.\s*([^/\n]{1,35}?)\s*/",
        lambda m: ("Ω" if m.group(1) == "Y" else m.group(1)) + f"({m.group(2).strip()})",
        res,
    )
    for _ in range(3):
        res = re.sub(r"([A-Za-z0-9\]\)]|\.\.\.)\s*;\s*([A-Za-z0-9\.]|\.\.\.)", r"\1, \2", res)
    return res


def _estimate_median_font_size(doc: fitz.Document, page_indices: list[int]) -> float:
    sizes = []
    step = max(1, len(page_indices) // 6)
    for pno in page_indices[::step]:
        if pno >= len(doc):
            continue
        for blk in doc[pno].get_text("dict").get("blocks", []):
            if blk.get("type", 0) != 0:
                continue
            for line in blk.get("lines", []):
                for sp in line.get("spans", []):
                    if len(sp.get("text", "").strip()) >= 3:
                        sizes.append(float(sp.get("size", 11.0)))
    return statistics.median(sizes) if sizes else 11.0


def _extract_block_metadata(block_dict: dict) -> dict:
    """Tổng hợp text, font chủ đạo, cỡ chữ và tỷ lệ toán/monospace/Type-3 của một block."""
    lines_text = []
    total_chars = 0
    mono_chars = 0
    math_chars = 0
    t3_chars = 0
    bold_chars = 0
    weighted_size = 0.0
    has_clrs_encoding = False

    for line in block_dict.get("lines", []):
        span_parts = []
        line_has_t3 = False
        for sp in line.get("spans", []):
            raw_txt = sp.get("text", "")
            font = sp.get("font", "")
            if TYPE3_FONT_RE.search(font) or "nvgaxr" in font.lower() or "\u00fb" in raw_txt or "\u00fc" in raw_txt:
                has_clrs_encoding = True
            if TYPE3_FONT_RE.search(font):
                line_has_t3 = True
            txt = _repair_span_text(font, raw_txt)
            span_parts.append(txt)
            n = len(txt.strip())
            if n == 0:
                continue
            size = float(sp.get("size", 11.0))
            flags = int(sp.get("flags", 0))
            total_chars += n
            weighted_size += size * n
            if MONO_FONT_RE.search(font) or (flags & 1):
                mono_chars += n
            if TYPE3_FONT_RE.search(font):
                t3_chars += n
            math_chars += _count_math_chars(font, txt)
            if (flags & 16) or ("bold" in font.lower()):
                bold_chars += n
        joined = "".join(span_parts)
        if line_has_t3 or has_clrs_encoding:
            joined = _repair_clrs_line_text(joined)
        lines_text.append(joined)

    raw_text = "\n".join(lines_text).strip()
    denom = max(1, total_chars)
    return {
        "rect": fitz.Rect(block_dict["bbox"]),
        "text": raw_text,
        "avg_size": weighted_size / denom,
        "mono_ratio": mono_chars / denom,
        "math_ratio": math_chars / denom,
        "t3_ratio": t3_chars / denom,
        "bold_ratio": bold_chars / denom,
        "total_chars": total_chars,
    }


def _is_code_meta(meta: dict) -> bool:
    raw_text = meta["text"]
    unicode_math = len(MATH_UNICODE_RE.findall(raw_text))
    return (meta["mono_ratio"] >= 0.50 and unicode_math == 0) or bool(CODE_SYNTAX_RE.search(raw_text))


def _is_display_formula_meta(meta: dict) -> bool:
    """Nhận diện khối công thức toán hiển thị độc lập (không phụ thuộc avg_words)."""
    if _is_code_meta(meta):
        return False
    raw = meta["text"]
    prose_words = _count_prose_words(raw)
    unicode_math = len(MATH_UNICODE_RE.findall(raw))
    if meta["math_ratio"] >= 0.40 and prose_words <= 4:
        return True
    if meta.get("t3_ratio", 0.0) >= 0.40 and len(raw) < 280 and prose_words <= 3:
        return True
    if re.search(r"\(\d+\.\d+\)\s*$", raw) and len(raw) < 280:
        return True
    if unicode_math >= 2 and len(raw) < 260 and prose_words <= 3:
        return True
    if (
        re.match(r"^\s*[A-Za-z][A-Za-z0-9_\s]{0,8}=\s*.+", raw)
        and len(raw) < 180
        and prose_words <= 3
    ):
        return True
    return False


def _is_pseudocode_meta(meta: dict) -> bool:
    raw = meta["text"]
    lines = [ln for ln in raw.splitlines() if ln.strip()]
    if re.match(r"^[A-Z]{2,}(?:-[A-Z0-9]+)+\s*\([^\)]*\)\s*$", raw.strip()):
        return True
    if len(lines) >= 3 and sum(1 for ln in lines if re.match(r"^\d{1,2}\s+\S", ln.strip())) >= 2:
        return True
    return False


def _classify_text_block(
    meta: dict,
    median_size: float,
    page: fitz.Page,
    pno: int,
    img_dir: Path | None,
    fig_counter: list[int],
) -> dict:
    raw_text = meta["text"]
    rect = meta["rect"]
    avg_size = meta["avg_size"]
    lines = [ln for ln in raw_text.splitlines() if ln.strip()]

    # 1. Khối mã code (kiểm tra trước math để tránh nhầm ký tự =, /, {, } trong code)
    if _is_code_meta(meta):
        return {"type": "code", "text": raw_text, "page": pno + 1, "_rect": rect}

    # 2. Công thức toán độc lập hoặc giả mã thuật toán (fallback khi không qua bước gộp cụm)
    if _is_display_formula_meta(meta) or (_is_pseudocode_meta(meta) and img_dir is not None):
        if img_dir:
            crop = fitz.Rect(
                max(0, rect.x0 - 2),
                max(0, rect.y0 - 0.5),
                min(page.rect.width, rect.x1 + 2),
                min(page.rect.height, rect.y1 + 0.5),
            )
            pix = page.get_pixmap(clip=crop, dpi=250)
            img_path = img_dir / f"formula_p{pno+1}_{fig_counter[0]}.png"
            pix.save(str(img_path))
            fig_counter[0] += 1
            return {
                "type": "formula_image",
                "path": str(img_path),
                "text": raw_text,
                "width_pt": crop.width,
                "page": pno + 1,
                "_rect": rect,
            }
        return {"type": "formula_text", "text": raw_text, "page": pno + 1, "_rect": rect}

    # 3. Tiêu đề chương
    if (
        re.search(r"([A-Z]\s+){3,}[A-Z]", raw_text)
        or re.match(r"^Chapter\s+\d+\b", raw_text, re.IGNORECASE)
        or (avg_size >= median_size * 1.55 and len(raw_text) < 120)
    ):
        return {
            "type": "chapter_title",
            "text": normalize_spaced_title(raw_text),
            "page": pno + 1,
            "_rect": rect,
        }

    # 4. Tiêu đề mục H1 / H2
    if re.match(r"^\d+\.\d+\.\d+\s+", raw_text):
        clean_h = re.sub(r"\s+", " ", raw_text)
        return {"type": "heading_2", "text": clean_h, "page": pno + 1, "_rect": rect}

    if re.match(r"^\d+\.\d+\s+", raw_text) or re.match(r"^\d+\.\d+\s*\n", raw_text):
        clean_h = re.sub(r"(\d+\.\d+)\s*\n\s*", r"\1 ", raw_text)
        clean_h = re.sub(r"\s+", " ", clean_h)
        return {"type": "heading_1", "text": clean_h, "page": pno + 1, "_rect": rect}

    if avg_size >= median_size * 1.25 and len(raw_text) < 120 and not raw_text.endswith("."):
        clean_h = re.sub(r"\s+", " ", raw_text)
        return {"type": "heading_1", "text": clean_h, "page": pno + 1, "_rect": rect}

    # 5. Danh sách gạch đầu dòng / đánh số
    if (
        raw_text.startswith(("z\n", "–\n", "•", "▪", "◦", "\uf0b7", "- ", "* "))
        or re.match(r"^(?:\(?\d+[\.\)]|\(?[a-z][\.\)])\s+\S", raw_text)
    ):
        num_match = re.match(r"^(\(?\d+[\.\)]|\(?[a-z][\.\)])\s+(.*)$", raw_text, re.DOTALL)
        if num_match:
            prefix, body = num_match.group(1), num_match.group(2)
            clean_b = f"{prefix} {re.sub(r'(\w+)-\n(\w+)', r'\1\2', body)}"
        else:
            clean_b = BULLET_PREFIX_RE.sub("", raw_text, count=1)
            clean_b = re.sub(r"(\w+)-\n(\w+)", r"\1\2", clean_b)
        clean_b = re.sub(r"\s+", " ", clean_b).strip()
        return {"type": "bullet", "text": clean_b, "page": pno + 1, "_rect": rect}

    # 6. Tiêu đề phụ nhỏ (heading_2) — cấm gán nếu chứa toán tử/công thức hoặc nhãn ngắn (a)
    if (
        (len(lines) <= 2 and len(raw_text) < 75 and not raw_text.endswith("."))
        and not re.search(r"[=+≤≥∑∫]|^\([a-z]\)$", raw_text.strip())
        and meta.get("t3_ratio", 0.0) < 0.30
        and (meta["bold_ratio"] >= 0.70 or avg_size >= median_size * 1.10 or len(raw_text) < 55)
    ):
        return {
            "type": "heading_2",
            "text": re.sub(r"\s+", " ", raw_text),
            "page": pno + 1,
            "_rect": rect,
        }

    # 7. Đoạn văn thông thường
    clean_p = re.sub(r"(\w+)-\n(\w+)", r"\1\2", raw_text).replace("\n", " ")
    clean_p = re.sub(r"\s+", " ", clean_p).strip()
    return {"type": "paragraph", "text": clean_p, "page": pno + 1, "_rect": rect}


def _sort_items_reading_order(items: list[dict], page: fitz.Page) -> list[dict]:
    """Sắp xếp phần tử theo đúng thứ tự đọc (hỗ trợ cả 1 cột và 2 cột)."""
    is_two_col, mid = detect_two_column_page(page)
    if not is_two_col:
        return sorted(items, key=lambda it: (round(it["_rect"].y0, 1), round(it["_rect"].x0, 1)))

    w = page.rect.width
    two_col_ys = []
    for it in items:
        r = it["_rect"]
        if r.width < 0.52 * w and (r.x1 <= mid + 0.03 * w or r.x0 >= mid - 0.03 * w):
            two_col_ys.append(r.y0)
    col_start_y = min(two_col_ys) if two_col_ys else 0.0
    col_end_y = max(two_col_ys) if two_col_ys else page.rect.height

    top_full, left_col, right_col, bottom_full = [], [], [], []
    for it in items:
        r = it["_rect"]
        if r.width >= 0.55 * w:
            if r.y0 <= col_start_y + 10:
                top_full.append(it)
            elif r.y0 >= col_end_y - 10:
                bottom_full.append(it)
            elif r.x0 + r.width * 0.5 <= mid:
                left_col.append(it)
            else:
                right_col.append(it)
        elif r.x0 + r.width * 0.5 <= mid + 0.02 * w:
            left_col.append(it)
        else:
            right_col.append(it)

    key_y = lambda it: (round(it["_rect"].y0, 1), round(it["_rect"].x0, 1))
    return (
        sorted(top_full, key=key_y)
        + sorted(left_col, key=key_y)
        + sorted(right_col, key=key_y)
        + sorted(bottom_full, key=key_y)
    )


def _normalize_table_rows(raw_rows: list[list]) -> tuple[list[str], list[list[str]]] | None:
    if not raw_rows or len(raw_rows) < 2:
        return None
    ncols = max(len(r) for r in raw_rows)
    if ncols < 2 or ncols > 6:
        return None
    cleaned = []
    non_empty = 0
    total_cells = len(raw_rows) * ncols
    for r in raw_rows:
        row = []
        for idx in range(ncols):
            val = r[idx] if idx < len(r) else ""
            cell_txt = re.sub(r"\s+", " ", str(val or "")).strip()
            if len(cell_txt) > 400:
                return None
            if cell_txt:
                non_empty += 1
            row.append(cell_txt)
        cleaned.append(row)
    if non_empty / max(1, total_cells) < 0.35:
        return None
    return cleaned[0], cleaned[1:]


def extract_pdf_structure(
    pdf_path: Path, pages: list[int] | None = None, img_dir: Path | None = None
) -> list[dict]:
    """Trích xuất nội dung có cấu trúc từ PDF (văn bản, bảng, sơ đồ vector, ảnh raster, công thức)."""
    doc = fitz.open(str(pdf_path))
    try:
        total_pages = len(doc)
        page_indices = pages if pages is not None else list(range(total_pages))
        if img_dir:
            img_dir.mkdir(parents=True, exist_ok=True)

        running_patterns = detect_running_headers_footers(doc, page_indices)
        median_size = _estimate_median_font_size(doc, page_indices)
        fig_counter = [1]
        elements = []

        for pno in page_indices:
            if pno < 0 or pno >= total_pages:
                continue
            page = doc[pno]
            page_items = []
            excluded_rects: list[fitz.Rect] = []

            # Lấy trước metadata text blocks để tra caption chính xác
            raw_text_blocks = []
            for blk in page.get_text("dict").get("blocks", []):
                if blk.get("type", 0) != 0:
                    continue
                meta = _extract_block_metadata(blk)
                if not meta["text"] or is_running_header_footer(
                    meta["text"], meta["rect"], page.rect.height, running_patterns
                ):
                    continue
                raw_text_blocks.append(meta)

            # 1. Trích xuất bảng biểu có cấu trúc TRƯỚC để loại trừ khung lưới bảng khỏi vector clustering
            table_rects: list[fitz.Rect] = []
            try:
                for tab in page.find_tables():
                    bx = fitz.Rect(tab.bbox)
                    if bx.width < 120 or bx.height < 50:
                        continue
                    table_rects.append(bx)
                    excluded_rects.append(bx)
                    caption = _find_nearby_caption(
                        raw_text_blocks, bx, re.compile(r"^(?:Table|Bảng)\s+\d+", re.I), excluded_rects, prefer="above"
                    )
                    parsed = _normalize_table_rows(tab.extract())
                    if parsed is not None:
                        headers, rows = parsed
                        page_items.append(
                            {
                                "type": "table",
                                "headers": headers,
                                "rows": rows,
                                "caption": caption or f"Bảng dữ liệu (Trang {pno+1})",
                                "page": pno + 1,
                                "_rect": bx,
                            }
                        )
                    elif img_dir:
                        clip = fitz.Rect(
                            max(0, bx.x0 - 2),
                            max(0, bx.y0 - 2),
                            min(page.rect.width, bx.x1 + 2),
                            min(page.rect.height, bx.y1 + 2),
                        )
                        pix = page.get_pixmap(clip=clip, dpi=200)
                        img_path = img_dir / f"table_p{pno+1}_{fig_counter[0]}.png"
                        pix.save(str(img_path))
                        fig_counter[0] += 1
                        page_items.append(
                            {
                                "type": "image",
                                "path": str(img_path),
                                "caption": caption or f"Bảng số liệu kỹ thuật (Trang {pno+1})",
                                "width_pt": clip.width,
                                "page": pno + 1,
                                "_rect": clip,
                            }
                        )
            except Exception:
                pass

            # 2. Phân cụm sơ đồ vector (loại trừ nét vẽ nằm trong bảng đã trích, hút nhãn phụ ngắn)
            if img_dir:
                non_table_drawings = []
                for d in page.get_drawings():
                    dr = d.get("rect")
                    if dr is None:
                        continue
                    d_rect = fitz.Rect(dr)
                    if any(
                        tr.intersects(d_rect) and (tr & d_rect).get_area() >= 0.5 * max(1.0, d_rect.get_area())
                        for tr in table_rects
                    ):
                        continue
                    non_table_drawings.append(d)

                for crop_rect in cluster_drawing_rects(non_table_drawings, page.rect):
                    expanded = fitz.Rect(crop_rect)
                    for blk in raw_text_blocks:
                        br = blk["rect"]
                        btxt = blk["text"].strip()
                        if any(ex == br or ex.contains(br) for ex in excluded_rects):
                            continue
                        if (
                            len(btxt) <= 18
                            and _count_prose_words(btxt) == 0
                            and not re.match(r"^(?:Figure|Fig\.?|Table|Hình|Bảng|Chapter)\b", btxt, re.I)
                            and br.x0 >= crop_rect.x0 - 25
                            and br.x1 <= crop_rect.x1 + 25
                            and br.y0 >= crop_rect.y0 - 24
                            and br.y1 <= crop_rect.y1 + 24
                        ):
                            expanded |= br
                            excluded_rects.append(br)
                    crop_rect = expanded & page.rect
                    excluded_rects.append(crop_rect)
                    pix = page.get_pixmap(clip=crop_rect, dpi=200)
                    img_path = img_dir / f"diagram_p{pno+1}_{fig_counter[0]}.png"
                    pix.save(str(img_path))
                    fig_counter[0] += 1
                    caption = _find_nearby_caption(
                        raw_text_blocks, crop_rect, re.compile(r"^(?:Figure|Fig\.?|Hình)\s+\d+", re.I), excluded_rects, prefer="below"
                    ) or f"Sơ đồ minh họa kỹ thuật (Trang {pno+1})"
                    page_items.append(
                        {
                            "type": "image",
                            "path": str(img_path),
                            "caption": caption,
                            "width_pt": crop_rect.width,
                            "page": pno + 1,
                            "_rect": crop_rect,
                        }
                    )

            # 3. Trích xuất ảnh raster nhúng
            if img_dir:
                page_area = max(1.0, page.rect.width * page.rect.height)
                for info in page.get_image_info(xrefs=True):
                    r = fitz.Rect(info["bbox"])
                    if r.width < 60 or r.height < 60:
                        continue
                    if (r.width * r.height) / page_area > 0.92:
                        continue
                    if any(ex.intersects(r) and (ex & r).get_area() > 0.5 * r.get_area() for ex in excluded_rects):
                        continue
                    clip = r & page.rect
                    if clip.is_empty:
                        continue
                    excluded_rects.append(clip)
                    pix = page.get_pixmap(clip=clip, dpi=200)
                    img_path = img_dir / f"figure_p{pno+1}_{fig_counter[0]}.png"
                    pix.save(str(img_path))
                    fig_counter[0] += 1
                    caption = _find_nearby_caption(
                        raw_text_blocks, clip, re.compile(r"^(?:Figure|Fig\.?|Hình)\s+\d+", re.I), excluded_rects, prefer="below"
                    ) or f"Hình minh họa (Trang {pno+1})"
                    page_items.append(
                        {
                            "type": "image",
                            "path": str(img_path),
                            "caption": caption,
                            "width_pt": clip.width,
                            "page": pno + 1,
                            "_rect": clip,
                        }
                    )

            # 3.5 Caption-anchored fallback cho bảng không kẻ khung (vd: Figure 14.1 trong CLRS)
            if img_dir:
                for cap_blk in raw_text_blocks:
                    cap_txt = cap_blk["text"].strip()
                    cap_rect = cap_blk["rect"]
                    if not re.match(r"^(?:Figure|Fig\.?|Table|Hình|Bảng)\s+\d+", cap_txt, re.I):
                        continue
                    if any(ex == cap_rect or ex.contains(cap_rect) for ex in excluded_rects):
                        continue
                    above_cands = [
                        b for b in raw_text_blocks
                        if not any(ex == b["rect"] or ex.contains(b["rect"]) or ex.intersects(b["rect"]) for ex in excluded_rects)
                        and b["rect"].y1 <= cap_rect.y0 + 2
                        and 0 <= cap_rect.y0 - b["rect"].y1 <= 115
                    ]
                    above_cands.sort(key=lambda b: b["rect"].y0, reverse=True)
                    table_data_blks = []
                    prev_y0 = cap_rect.y0
                    for b in above_cands:
                        btxt = b["text"].strip()
                        if (
                            _count_prose_words(btxt) >= 8
                            or len(btxt) > 240
                            or re.match(r"^(?:Figure|Fig\.?|Table|Chapter|\d+\.\d+)\b", btxt, re.I)
                            or prev_y0 - b["rect"].y1 > 30
                        ):
                            break
                        table_data_blks.append(b)
                        prev_y0 = b["rect"].y0
                    if table_data_blks:
                        u_rect = fitz.Rect(table_data_blks[0]["rect"])
                        for b in table_data_blks[1:]:
                            u_rect |= b["rect"]
                        if u_rect.width >= 100 and u_rect.height >= 16:
                            probe = fitz.Rect(u_rect.x0 - 8, u_rect.y0 - 8, u_rect.x1 + 8, u_rect.y1 + 8)
                            for d in page.get_drawings():
                                dr = d.get("rect")
                                if dr and dr.height < 60 and dr.intersects(probe):
                                    u_rect |= dr
                            clip = fitz.Rect(
                                max(0, u_rect.x0 - 4),
                                max(0, u_rect.y0 - 3),
                                min(page.rect.width, u_rect.x1 + 4),
                                min(page.rect.height, u_rect.y1 + 3),
                            )
                            excluded_rects.append(clip)
                            excluded_rects.append(cap_rect)
                            for b in table_data_blks:
                                excluded_rects.append(b["rect"])
                            pix = page.get_pixmap(clip=clip, dpi=250)
                            img_path = img_dir / f"anchored_table_p{pno+1}_{fig_counter[0]}.png"
                            pix.save(str(img_path))
                            fig_counter[0] += 1
                            page_items.append(
                                {
                                    "type": "image",
                                    "path": str(img_path),
                                    "caption": re.sub(r"\s+", " ", cap_txt),
                                    "width_pt": clip.width,
                                    "page": pno + 1,
                                    "_rect": clip,
                                }
                            )

            # 4. Phân loại khối văn bản còn lại + gộp cụm công thức & giả mã
            remaining_blocks = []
            for meta in raw_text_blocks:
                b_rect = meta["rect"]
                txt = meta["text"]
                is_caption = bool(re.match(r"^(?:Figure|Fig\.?|Table|Hình|Bảng)\s+\d+", txt, re.I))
                if any(
                    ex.contains(b_rect) or (ex.intersects(b_rect) and not is_caption)
                    for ex in excluded_rects
                ):
                    continue
                remaining_blocks.append(meta)

            wide_prose_rects = [
                m["rect"]
                for m in remaining_blocks
                if m["rect"].width >= 200
                and _count_prose_words(m["text"]) >= 6
                and not _is_display_formula_meta(m)
                and not _is_pseudocode_meta(m)
            ]

            formula_metas = []
            pseudo_metas = []
            other_metas = []
            for m in remaining_blocks:
                if _is_display_formula_meta(m):
                    r = m["rect"]
                    is_numbered = bool(re.search(r"\(\d+\.\d+\)\s*$", m["text"]))
                    overlaps_wide = any(
                        min(r.y1, pr.y1) - max(r.y0, pr.y0) > 4 for pr in wide_prose_rects
                    )
                    if r.width < 75 and not is_numbered and overlaps_wide:
                        continue
                    formula_metas.append(m)
                elif _is_pseudocode_meta(m) and img_dir is not None:
                    pseudo_metas.append(m)
                else:
                    other_metas.append(m)

            def _merge_rects(groups: list[list], y_tol: float, x_tol: float) -> list[list]:
                merged_flag = True
                while merged_flag:
                    merged_flag = False
                    next_g = []
                    used = [False] * len(groups)
                    for i in range(len(groups)):
                        if used[i]:
                            continue
                        cur_r = fitz.Rect(groups[i][0])
                        cur_t = list(groups[i][1])
                        used[i] = True
                        changed = True
                        while changed:
                            changed = False
                            for j in range(i + 1, len(groups)):
                                if used[j]:
                                    continue
                                rj = groups[j][0]
                                v_ov = min(cur_r.y1, rj.y1) - max(cur_r.y0, rj.y0)
                                h_gap = max(0.0, max(cur_r.x0, rj.x0) - min(cur_r.x1, rj.x1))
                                if v_ov >= -y_tol and h_gap <= x_tol:
                                    cur_r |= rj
                                    cur_t.extend(groups[j][1])
                                    used[j] = True
                                    changed = True
                                    merged_flag = True
                        next_g.append([cur_r, cur_t])
                    groups = next_g
                return groups

            if img_dir is not None:
                f_groups = _merge_rects([[fitz.Rect(m["rect"]), [m["text"]]] for m in formula_metas], y_tol=6.0, x_tol=45.0)
                p_groups = _merge_rects([[fitz.Rect(m["rect"]), [m["text"]]] for m in pseudo_metas], y_tol=14.0, x_tol=30.0)
                for u_rect, texts in f_groups + p_groups:
                    clip = fitz.Rect(
                        max(0, u_rect.x0 - 2.0),
                        max(0, u_rect.y0 - 0.5),
                        min(page.rect.width, u_rect.x1 + 2.0),
                        min(page.rect.height, u_rect.y1 + 0.5),
                    )
                    for om in other_metas:
                        or_ = om["rect"]
                        if or_.y1 <= u_rect.y0 + 0.5 and clip.y0 < or_.y1:
                            clip.y0 = or_.y1 + 0.2
                        if or_.y0 >= u_rect.y1 - 0.5 and clip.y1 > or_.y0:
                            clip.y1 = or_.y0 - 0.2
                    if clip.is_empty or clip.height < 4:
                        clip = u_rect & page.rect
                    pix = page.get_pixmap(clip=clip, dpi=250)
                    img_path = img_dir / f"formula_p{pno+1}_{fig_counter[0]}.png"
                    pix.save(str(img_path))
                    fig_counter[0] += 1
                    page_items.append(
                        {
                            "type": "formula_image",
                            "path": str(img_path),
                            "text": "\n".join(texts),
                            "width_pt": clip.width,
                            "page": pno + 1,
                            "_rect": u_rect,
                        }
                    )
            else:
                for m in formula_metas + pseudo_metas:
                    other_metas.append(m)

            for meta in other_metas:
                page_items.append(
                    _classify_text_block(meta, median_size, page, pno, img_dir, fig_counter)
                )

            for item in _sort_items_reading_order(page_items, page):
                item.pop("_rect", None)
                elements.append(item)

        return elements
    finally:
        doc.close()

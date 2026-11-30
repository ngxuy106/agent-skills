"""
Report Architect v2.0 - Anti-AI Slop & Placeholder Auditor
Kiểm tra tệp Word (.docx) hoặc Markdown (.md) để phát hiện dấu hiệu văn phong AI
(tiếng Việt & tiếng Anh), nhịp câu đơn điệu, lạm dụng gạch đầu dòng in đậm và placeholder chưa điền.
"""

import re
import sys
import json
import math
import argparse
from pathlib import Path

S1_PATTERNS = [
    ("VN_CONTEXT_CLICHE", r"trong\s+bối\s+cảnh\s+[^\n.]{0,60}phát\s+triển"),
    ("VN_UNDENIABLE", r"không\s+thể\s+phủ\s+nhận"),
    ("VN_NOT_ONLY_BUT_ALSO", r"không\s+chỉ\s+[^\n.]{1,80}\s+mà\s+còn"),
    ("VN_PIVOTAL_ROLE", r"đóng\s+vai\s+trò\s+(?:then\s+chốt|quan\s+trọng\s+hàng\s+đầu|xương\s+sống|cốt\s+lõi)"),
    ("VN_INFLATED_ADV", r"một\s+cách\s+(?:hiệu\s+quả|toàn\s+diện|tối\s+ưu|liền\s+mạch|đáng\s+kể|mượt\s+mà)"),
    ("VN_OPEN_ERA", r"mở\s+ra\s+(?:kỷ\s+nguyên|triển\s+vọng|chân\s+trời|tương\s+lai)"),
    ("VN_SOLID_FOUNDATION", r"nền\s+tảng\s+vững\s+chắc"),
    ("VN_CHATBOT_RESIDUE", r"(?:dưới\s+đây\s+là|hy\s+vọng\s+(?:báo\s+cáo|bài\s+viết|tài\s+liệu)\s+này)"),
    ("DOUBLE_CAPTION", r"hình:\s*hình"),
    ("EN_TESTAMENT", r"\bserves\s+as\s+a\s+testament\b"),
    ("EN_DELVE", r"\bdelve(?:s|d|ing)?\s+into\b"),
    ("EN_TAPESTRY", r"\btapestry\s+of\b"),
    ("EN_PIVOTAL", r"\bpivotal\s+role\b"),
    ("EN_SEAMLESS", r"\bseamless(?:ly)?\b"),
    ("EN_CUTTING_EDGE", r"\bcutting-edge\b"),
    ("EN_TODAY_CLICHE", r"\bin\s+today['’]s\s+(?:fast-paced|rapidly\s+evolving)\b"),
    ("EN_WORTH_NOTING", r"\bit\s+is\s+(?:worth\s+noting|important\s+to\s+note)\s+that\b"),
]

TRANSITION_OPENERS_RE = re.compile(
    r"^(?:Hơn\s+nữa|Bên\s+cạnh\s+đó|Ngoài\s+ra|Tóm\s+lại|Nhìn\s+chung|Furthermore|Moreover|In\s+conclusion|Additionally)\s*[,:]",
    re.IGNORECASE,
)

PLACEHOLDER_RE = re.compile(r"\[\s*\]|\[[A-ZÀ-Ỹa-zà-ỹ0-9_/\s,\.\-]{2,50}\]")


def _configure_utf8():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def _load_paragraphs(path: Path) -> tuple[list[str], int]:
    """Trả về danh sách đoạn văn bản và số chuỗi bullet có nhãn in đậm mở đầu."""
    bold_lead_bullets = 0
    if path.suffix.lower() == ".docx":
        from docx import Document
        doc = Document(str(path))
        paras = []
        run_bold_streak = 0
        max_streak = 0
        for p in doc.paragraphs:
            txt = p.text.strip()
            if not txt:
                continue
            paras.append(txt)
            is_bullet = bool(p.style and "List" in (p.style.name or ""))
            first_bold_colon = bool(
                p.runs and p.runs[0].bold and p.runs[0].text.strip().endswith(":")
            )
            if is_bullet and first_bold_colon:
                run_bold_streak += 1
                max_streak = max(max_streak, run_bold_streak)
            else:
                run_bold_streak = 0
        bold_lead_bullets = max_streak
        for tbl in doc.tables:
            for row in tbl.rows:
                for cell in row.cells:
                    ct = cell.text.strip()
                    if ct:
                        paras.append(ct)
        return paras, bold_lead_bullets

    raw_lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    paras = []
    streak = 0
    max_streak = 0
    in_code = False
    for line in raw_lines:
        s = line.strip()
        if s.startswith("```"):
            in_code = not in_code
            continue
        if in_code or not s:
            continue
        paras.append(s)
        if re.match(r"^(?:[\-\*•]|\d+\.)\s+\*\*[^*]+:\*\*", s):
            streak += 1
            max_streak = max(max_streak, streak)
        else:
            streak = 0
    return paras, max_streak


def audit_document(path: Path) -> dict:
    """Quét S1/S2 AI tells, burstiness nhịp câu và placeholder chưa điền."""
    paras, bold_lead_streak = _load_paragraphs(path)
    full_text = "\n".join(paras)
    words = re.findall(r"\S+", full_text)
    word_count = len(words)

    s1_hits = []
    for code, pat in S1_PATTERNS:
        for m in re.finditer(pat, full_text, re.IGNORECASE):
            start = max(0, m.start() - 25)
            end = min(len(full_text), m.end() + 25)
            snippet = full_text[start:end].replace("\n", " ")
            s1_hits.append({"code": code, "match": m.group(0), "context": snippet})

    s2_warnings = []
    em_dash_count = full_text.count("—")
    em_per_1k = (em_dash_count / max(1, word_count)) * 1000.0
    if em_dash_count >= 3 and em_per_1k > 4.0:
        s2_warnings.append(
            f"Lạm dụng gạch nối dài '—' ({em_dash_count} lần, ~{em_per_1k:.1f}/1000 từ)."
        )

    if bold_lead_streak >= 4:
        s2_warnings.append(
            f"Có chuỗi {bold_lead_streak} gạch đầu dòng liên tiếp mở bằng **Nhãn in đậm:**."
        )

    transition_hits = sum(1 for p in paras if TRANSITION_OPENERS_RE.match(p))
    if transition_hits >= 3:
        s2_warnings.append(
            f"Mở đầu đoạn bằng liên từ rập khuôn ('Hơn nữa/Ngoài ra/Tóm lại...') {transition_hits} lần."
        )

    # Burstiness nhịp câu (độ lệch chuẩn độ dài câu theo số từ)
    sentences = [
        s.strip()
        for s in re.split(r"(?<=[.!?])\s+", full_text)
        if len(s.strip().split()) >= 3
    ]
    burstiness = None
    if len(sentences) >= 6:
        lengths = [len(s.split()) for s in sentences]
        mean = sum(lengths) / len(lengths)
        variance = sum((x - mean) ** 2 for x in lengths) / len(lengths)
        burstiness = round(math.sqrt(variance), 2)
        if burstiness < 3.8:
            s2_warnings.append(
                f"Nhịp độ dài câu quá đều đặn (std_dev={burstiness} < 3.8); nên xen kẽ câu ngắn và câu dài."
            )

    placeholders = []
    for m in PLACEHOLDER_RE.finditer(full_text):
        tok = m.group(0)
        if not re.match(r"^\[\d+\]$", tok):  # Bỏ qua trích dẫn [1], [2]
            placeholders.append(tok)

    verdict = "NEEDS_POLISH" if (s1_hits or s2_warnings) else "CLEAN"
    return {
        "file": str(path),
        "verdict": verdict,
        "word_count": word_count,
        "sentence_count": len(sentences),
        "burstiness_std": burstiness,
        "s1_count": len(s1_hits),
        "s1_hits": s1_hits,
        "s2_warnings": s2_warnings,
        "unfilled_placeholders": placeholders[:20],
    }


def main():
    _configure_utf8()
    parser = argparse.ArgumentParser(description="Audit DOCX/Markdown report for AI writing tells")
    parser.add_argument("file", help="Đường dẫn tới file .docx hoặc .md")
    parser.add_argument("--json", action="store_true", help="Xuất kết quả dạng JSON")
    parser.add_argument("--strict", action="store_true", help="Trả exit code 2 nếu NEEDS_POLISH")
    args = parser.parse_args()

    target = Path(args.file).resolve()
    if not target.exists():
        print(f"ERROR: File not found: {target}", file=sys.stderr)
        sys.exit(1)

    report = audit_document(target)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"=== SLOP CHECKER: {report['verdict']} ({target.name}) ===")
        print(
            f"Từ: {report['word_count']} | Câu: {report['sentence_count']} | "
            f"Burstiness std: {report['burstiness_std']}"
        )
        if report["s1_hits"]:
            print(f"[S1 - Cần sửa ngay: {report['s1_count']}]")
            for hit in report["s1_hits"][:15]:
                print(f"  - {hit['code']}: \"{hit['match']}\" -> ...{hit['context']}...")
        if report["s2_warnings"]:
            print("[S2 - Cảnh báo nhịp/format]")
            for w in report["s2_warnings"]:
                print(f"  - {w}")
        if report["unfilled_placeholders"]:
            print(f"[Placeholder chưa điền ({len(report['unfilled_placeholders'])})]: {report['unfilled_placeholders'][:6]}")

    if args.strict and report["verdict"] != "CLEAN":
        sys.exit(2)


if __name__ == "__main__":
    main()

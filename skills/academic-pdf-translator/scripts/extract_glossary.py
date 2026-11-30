"""
Academic PDF Translator v4.0 - Module 1: Extract Technical Glossary
Lấy mẫu đều xuyên phạm vi trang mục tiêu, gọi Gemini API với model linh hoạt,
hỗ trợ gộp từ điển có sẵn và xuất JSON + CSV (UTF-8 BOM).
"""

import os
import sys
import csv
import json
import time
import argparse
import urllib.request
from pathlib import Path

SKILL_SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SKILL_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SKILL_SCRIPTS_DIR))

from pdf_analyzer import configure_utf8_stdio, sample_page_indices
from translation_cache import get_gemini_api_key

FALLBACK_GEMINI_MODELS = [
    "gemini-3.8-flash",
    "gemini-3.5-flash-lite",
]


def parse_pages_arg(pages_str: str) -> list[int] | None:
    """Chuyển đổi chuỗi '1-5,8' thành chỉ mục 0-based."""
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


def extract_pdf_sample_text(
    pdf_path: Path, pages: list[int] | None = None, max_samples: int = 10
) -> str:
    """Trích xuất mẫu văn bản phân bố đều trong phạm vi trang mục tiêu."""
    try:
        import fitz
        doc = fitz.open(str(pdf_path))
        try:
            total = len(doc)
            candidates = (
                [p for p in pages if 0 <= p < total]
                if pages is not None
                else list(range(total))
            )
            # Ưu tiên bỏ qua trang bìa/trống < 150 ký tự nếu còn đủ trang nội dung
            content_pages = [p for p in candidates if len((doc[p].get_text() or "").strip()) >= 150]
            pool = content_pages if len(content_pages) >= 3 else candidates
            sampled = sample_page_indices(total, pool, max_samples=max_samples)
            parts = []
            for pno in sampled:
                parts.append(f"\n--- Trang {pno + 1} ---\n" + (doc[pno].get_text() or "")[:2000])
            return "".join(parts)[:18000]
        finally:
            doc.close()
    except Exception as exc:
        print(f"⚠️ Không thể đọc PDF bằng PyMuPDF ({exc}), chuyển sang pypdf...")
        try:
            import pypdf
            reader = pypdf.PdfReader(str(pdf_path))
            sampled = sample_page_indices(len(reader.pages), pages, max_samples=max_samples)
            return "\n".join(
                [(reader.pages[i].extract_text() or "")[:2000] for i in sampled]
            )[:18000]
        except Exception:
            return ""


def load_glossary_file(path: Path) -> list[dict]:
    """Đọc từ điển tùy chỉnh từ JSON hoặc CSV."""
    if not path or not path.exists():
        return []
    items = []
    if path.suffix.lower() == ".json":
        data = json.loads(path.read_text(encoding="utf-8"))
        raw = data.get("glossary", data if isinstance(data, list) else [])
        for it in raw:
            src = str(it.get("src", "")).strip()
            tgt = str(it.get("tgt", "")).strip()
            vi = str(it.get("vi", "")).strip()
            if src and tgt:
                items.append({"src": src, "tgt": tgt, "vi": vi or _extract_vi_part(src, tgt)})
    elif path.suffix.lower() == ".csv":
        with open(path, "r", encoding="utf-8-sig", newline="") as f:
            reader = csv.reader(f)
            header = next(reader, None)
            for row in reader:
                if len(row) >= 2 and row[0].strip() and row[1].strip():
                    src, tgt = row[0].strip(), row[1].strip()
                    vi = row[2].strip() if len(row) >= 3 and row[2].strip() else _extract_vi_part(src, tgt)
                    items.append({"src": src, "tgt": tgt, "vi": vi})
    return items


def _extract_vi_part(src: str, tgt: str) -> str:
    if "(" in tgt and tgt.endswith(")"):
        return tgt.split("(", 1)[1][:-1].strip()
    return tgt if tgt.lower() != src.lower() else src


def generate_bilingual_glossary(
    sample_text: str,
    api_key: str,
    subject_hint: str = "",
    model_override: str = "",
) -> dict:
    """Gọi Gemini REST API bóc tách 15-25 thuật ngữ cơ chế chuyên sâu."""
    candidates = []
    if model_override:
        candidates.append(model_override)
    env_model = os.environ.get("ACADEMIC_TRANSLATOR_GEMINI_MODEL", "").strip()
    if env_model and env_model not in candidates:
        candidates.append(env_model)
    for m in FALLBACK_GEMINI_MODELS:
        if m not in candidates:
            candidates.append(m)

    headers = {"Content-Type": "application/json", "x-goog-api-key": api_key}
    prompt = f"""Bạn là chuyên gia ngôn ngữ học thuật kỹ thuật chuyên sâu.
Dưới đây là các đoạn mẫu trích đều từ tài liệu kỹ thuật / bài báo (gợi ý chuyên ngành: '{subject_hint}'):
---
{sample_text}
---

Nhiệm vụ của bạn:
1. Xác định chính xác lĩnh vực chuyên ngành cốt lõi của tài liệu.
2. Chọn lọc DUY NHẤT 15 - 25 THUẬT NGỮ CƠ CHẾ KỸ THUẬT CHUYÊN SÂU (Core Technical Mechanisms) xuất hiện trực tiếp trong tài liệu.

QUY TẮC LỌC THUẬT NGỮ NGHIÊM NGẶT (CHỐNG LOÃNG):
- CHỈ CHỌN KHÁI NIỆM / NGUYÊN LÝ / CƠ CHẾ ĐẶC THÙ.
  Ví dụ chuẩn:
  "Kernel": "Kernel (Nhân hệ điều hành)" (vi: "Nhân hệ điều hành")
  "System call": "System call (Lời gọi hệ thống)" (vi: "Lời gọi hệ thống")
  "Context switch": "Context switch (Chuyển đổi ngữ cảnh)" (vi: "Chuyển đổi ngữ cảnh")
- TUYỆT ĐỐI CẤM: từ tin học phổ thông đại trà (CPU, RAM, computer, hardware, software, system, data, file, directory, program, code, process, thread, user, memory, page, table, text, tool, command, function, variable, model, algorithm nếu đứng một mình) và tên riêng/thương hiệu (C, POSIX, Linux, Python, IEEE, Google).
- ĐỊNH DẠNG BẮT BUỘC:
  - "src": thuật ngữ tiếng Anh gốc
  - "tgt": "Tiếng Anh (Bản dịch tiếng Việt học thuật)"
  - "vi": "Bản dịch tiếng Việt học thuật"

Trả về JSON thuần túy:
{{
  "field": "Tên chuyên ngành",
  "glossary": [
    {{"src": "System call", "tgt": "System call (Lời gọi hệ thống)", "vi": "Lời gọi hệ thống"}}
  ]
}}
"""
    payload = json.dumps(
        {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {
                "temperature": 0.2,
                "maxOutputTokens": 2500,
                "responseMimeType": "application/json",
            },
        }
    ).encode("utf-8")

    import urllib.error
    last_err = None
    for model_name in candidates:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent"
        for attempt in range(2):
            try:
                req = urllib.request.Request(url, headers=headers, data=payload)
                with urllib.request.urlopen(req, timeout=20) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                raw_text = data["candidates"][0]["content"]["parts"][0]["text"].strip()
                if "```" in raw_text:
                    raw_text = raw_text.split("```json")[-1].split("```")[0].strip()
                parsed = json.loads(raw_text)
                for item in parsed.get("glossary", []):
                    if not item.get("vi"):
                        item["vi"] = _extract_vi_part(item.get("src", ""), item.get("tgt", ""))
                parsed["model_used"] = model_name
                return parsed
            except urllib.error.HTTPError as exc:
                last_err = f"{model_name}: HTTP {exc.code}"
                if exc.code in (400, 401, 403, 404):
                    break
                time.sleep(1.5)
            except Exception as exc:
                last_err = f"{model_name}: {exc}"
                time.sleep(1.5)
    raise RuntimeError(f"Lỗi khi gọi Gemini API ({candidates}): {last_err}")


def merge_glossaries(ai_items: list[dict], custom_items: list[dict]) -> list[dict]:
    """Gộp từ điển: mục do người dùng cung cấp được ưu tiên ghi đè theo lowercase key."""
    merged: dict[str, dict] = {}
    for it in ai_items:
        src = it.get("src", "").strip()
        if src:
            merged[src.lower()] = {
                "src": src,
                "tgt": it.get("tgt", src).strip(),
                "vi": it.get("vi") or _extract_vi_part(src, it.get("tgt", src)),
            }
    for it in custom_items:
        src = it.get("src", "").strip()
        if src:
            merged[src.lower()] = {
                "src": src,
                "tgt": it.get("tgt", src).strip(),
                "vi": it.get("vi") or _extract_vi_part(src, it.get("tgt", src)),
            }
    return list(merged.values())


def main():
    configure_utf8_stdio()
    parser = argparse.ArgumentParser(description="Extract bilingual technical glossary from PDF using Gemini")
    parser.add_argument("--pdf", required=True, help="Đường dẫn tới tệp PDF")
    parser.add_argument("--out", default="", help="Đường dẫn tệp output glossary.json")
    parser.add_argument("--subject", default="", help="Gợi ý chuyên ngành hoặc môn học")
    parser.add_argument("--pages", default="", help="Phạm vi trang cần lấy mẫu (vd: 1-20)")
    parser.add_argument("--model", default="", help="Model Gemini tùy chọn")
    parser.add_argument("--merge-glossary", default="", help="Đường dẫn glossary JSON/CSV có sẵn để gộp")
    args = parser.parse_args()

    pdf_path = Path(args.pdf).resolve()
    if not pdf_path.exists():
        print(f"❌ Không tìm thấy tệp: {pdf_path}")
        sys.exit(1)

    api_key = get_gemini_api_key()
    if not api_key:
        print("❌ Chưa cấu hình GEMINI_API_KEY trong môi trường hoặc Registry.")
        sys.exit(1)

    page_indices = parse_pages_arg(args.pages)
    print(f"🔍 [AI 1: Gemini] Đang lấy mẫu đều tài liệu từ: {pdf_path.name}...")
    sample_text = extract_pdf_sample_text(pdf_path, pages=page_indices)
    if not sample_text:
        sample_text = f"Tài liệu kỹ thuật: {pdf_path.stem}"

    print("🤖 [AI 1: Gemini] Đang bóc tách thuật ngữ chuyên ngành...")
    data = generate_bilingual_glossary(
        sample_text, api_key, subject_hint=args.subject, model_override=args.model
    )

    if args.merge_glossary:
        custom = load_glossary_file(Path(args.merge_glossary))
        if custom:
            data["glossary"] = merge_glossaries(data.get("glossary", []), custom)

    out_json = Path(args.out).resolve() if args.out else pdf_path.parent / "glossary.json"
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_csv = out_json.with_suffix(".csv")

    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    with open(out_csv, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["English Term", "Bilingual Target", "Concise Vietnamese"])
        for item in data.get("glossary", []):
            writer.writerow([item.get("src", ""), item.get("tgt", ""), item.get("vi", "")])

    print("✅ Đã tạo thành công từ điển chuyên ngành:")
    print(f"   - Model: {data.get('model_used', 'N/A')}")
    print(f"   - Lĩnh vực: {data.get('field', 'Kỹ thuật')}")
    print(f"   - Số lượng thuật ngữ: {len(data.get('glossary', []))}")
    print(f"   - Tệp JSON: {out_json}")
    print(f"   - Tệp CSV: {out_csv}")


if __name__ == "__main__":
    main()

"""
Academic PDF Translator v4.0 - Module 2B: Layout-Preserving Academic Paper Engine
Bao bọc pdf2zh (--babeldoc / native) và babeldoc CLI cho bài báo khoa học 2 cột,
nhiều công thức toán phức tạp; tự động tiêm từ điển vào LLM prompt và chuẩn hóa đầu ra.
"""

import os
import sys
import json
import shutil
import subprocess
from pathlib import Path

from translation_cache import get_gemini_api_key


def _find_cli_exe(name: str) -> str:
    """Tìm executable pdf2zh hoặc babeldoc trong PATH hoặc thư mục Scripts của Python."""
    found = shutil.which(name)
    if found:
        return found
    scripts_dir = Path(sys.executable).parent / "Scripts"
    for suffix in (".exe", ""):
        cand = scripts_dir / f"{name}{suffix}"
        if cand.exists():
            return str(cand)
    return name


def build_glossary_prompt_file(
    glossary_path: Path | None,
    out_prompt_path: Path,
    lang_in: str = "en",
    lang_out: str = "vi",
) -> Path | None:
    """Sinh tệp prompt string.Template tương thích pdf2zh --prompt kèm từ điển đã khóa."""
    if not glossary_path or not glossary_path.exists():
        return None
    data = json.loads(glossary_path.read_text(encoding="utf-8"))
    raw = data.get("glossary", data if isinstance(data, list) else [])
    if not raw:
        return None

    lines = [
        "You are a professional academic translator from ${lang_in} to ${lang_out}.",
        "Preserve all formula placeholders and formatting tags strictly.",
        "Use the following locked technical glossary (use bilingual 'English (Tiếng Việt)' on first key occurrence, concise Vietnamese afterward):",
    ]
    for it in raw[:30]:
        src = str(it.get("src", "")).strip()
        tgt = str(it.get("tgt", "")).strip()
        if src and tgt:
            lines.append(f"- {src} -> {tgt}")
    lines.append("")
    lines.append("Text to translate:")
    lines.append("${text}")

    out_prompt_path.parent.mkdir(parents=True, exist_ok=True)
    out_prompt_path.write_text("\n".join(lines), encoding="utf-8")
    return out_prompt_path


def _map_pdf2zh_service(service: str, model: str | None = None) -> str:
    svc = (service or "bing").strip().lower()
    if svc == "gemini":
        return f"gemini:{model}" if model else "gemini"
    if svc == "ollama":
        return f"ollama:{model or 'qwen2.5:7b'}"
    if svc in ("bing", "google"):
        return svc
    return svc


def build_layout_command(
    pdf_path: Path,
    work_dir: Path,
    pages_str: str = "",
    service: str = "bing",
    threads: int = 3,
    lang_in: str = "en",
    lang_out: str = "vi",
    backend: str = "pdf2zh-babeldoc",
    prompt_file: Path | None = None,
    keep_dual: bool = False,
    ignore_cache: bool = False,
    model: str | None = None,
    vfont: str = "",
) -> tuple[list[str], dict[str, str]]:
    """Tạo danh sách tham số CLI và biến môi trường cho nhánh Layout Engine."""
    env = os.environ.copy()
    svc = (service or "bing").strip().lower()

    if svc == "gemini":
        key = get_gemini_api_key()
        if key:
            env["GEMINI_API_KEY"] = key
        if model:
            env["GEMINI_MODEL"] = model

    if backend in ("pdf2zh-babeldoc", "pdf2zh"):
        runner = Path(__file__).resolve().parent / "pdf2zh_runner.py"
        if runner.exists():
            cmd = [sys.executable, str(runner)]
        else:
            cmd = [_find_cli_exe("pdf2zh")]
        cmd.extend([
            str(pdf_path),
            "-li", lang_in,
            "-lo", lang_out,
            "-s", _map_pdf2zh_service(svc, model),
            "-o", str(work_dir),
            "-t", str(max(1, threads)),
        ])
        if backend == "pdf2zh-babeldoc":
            cmd.append("--babeldoc")
        if pages_str:
            cmd.extend(["-p", pages_str])
        if ignore_cache:
            cmd.append("--ignore-cache")
        if prompt_file and prompt_file.exists() and svc in ("gemini", "ollama", "openai"):
            cmd.extend(["--prompt", str(prompt_file)])
        if vfont:
            cmd.extend(["-f", vfont])
        return cmd, env

    if backend == "babeldoc":
        exe = _find_cli_exe("babeldoc")
        cmd = [
            exe,
            "--files", str(pdf_path),
            "--lang-in", lang_in,
            "--lang-out", lang_out,
            "--output", str(work_dir),
            "--translate-table-text",
            "--no-watermark",
        ]
        if pages_str:
            cmd.extend(["--pages", pages_str])
        if not keep_dual:
            cmd.append("--no-dual")
        if ignore_cache:
            cmd.append("--ignore-cache")
        if vfont:
            cmd.extend(["--formular-font-pattern", vfont])
        if svc == "gemini":
            key = get_gemini_api_key() or ""
            cmd.extend([
                "--openai",
                "--openai-base-url", "https://generativelanguage.googleapis.com/v1beta/openai/",
                "--openai-model", model or "gemini-2.5-flash",
                "--openai-api-key", key,
            ])
        elif svc == "ollama":
            cmd.extend([
                "--openai",
                "--openai-base-url", "http://localhost:11434/v1",
                "--openai-model", model or "qwen2.5:7b",
                "--openai-api-key", "ollama",
            ])
        return cmd, env

    raise ValueError(f"Layout backend không hợp lệ: {backend}")


def _locate_generated_pdfs(work_dir: Path, stem: str) -> tuple[Path | None, Path | None]:
    """Tìm file mono và dual PDF do pdf2zh/babeldoc sinh ra trong work_dir."""
    pdfs = sorted(work_dir.glob("*.pdf"), key=lambda p: p.stat().st_mtime, reverse=True)
    mono_pdf = None
    dual_pdf = None
    for p in pdfs:
        lower = p.name.lower()
        if not lower.startswith(stem.lower()):
            continue
        if "mono" in lower and mono_pdf is None:
            mono_pdf = p
        elif "dual" in lower and dual_pdf is None:
            dual_pdf = p
    if mono_pdf is None:
        for p in pdfs:
            if "dual" not in p.name.lower():
                mono_pdf = p
                break
    return mono_pdf, dual_pdf


def run_layout_translation(
    pdf_path: Path,
    out_dir: Path,
    pages_str: str = "",
    service: str = "bing",
    threads: int = 3,
    lang_in: str = "en",
    lang_out: str = "vi",
    glossary_path: Path | None = None,
    backend: str = "pdf2zh-babeldoc",
    keep_dual: bool = False,
    ignore_cache: bool = False,
    model: str | None = None,
    vfont: str = "",
) -> dict:
    """Thực thi dịch PDF giữ nguyên bố cục 2 cột & công thức qua BabelDOC/pdf2zh."""
    out_dir.mkdir(parents=True, exist_ok=True)
    work_dir = out_dir / f"_layout_tmp_{pdf_path.stem}"
    work_dir.mkdir(parents=True, exist_ok=True)

    prompt_file = build_glossary_prompt_file(
        glossary_path, work_dir / "glossary_prompt.txt", lang_in=lang_in, lang_out=lang_out
    )
    cmd, env = build_layout_command(
        pdf_path=pdf_path,
        work_dir=work_dir,
        pages_str=pages_str,
        service=service,
        threads=threads,
        lang_in=lang_in,
        lang_out=lang_out,
        backend=backend,
        prompt_file=prompt_file,
        keep_dual=keep_dual,
        ignore_cache=ignore_cache,
        model=model,
        vfont=vfont,
    )

    print(f"🔬 [Nhánh B: {backend}] Đang chạy lệnh giữ nguyên layout & công thức toán...")
    proc = subprocess.run(cmd, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")

    if proc.returncode != 0:
        err_tail = (proc.stderr or proc.stdout or "").strip()[-800:]
        return {
            "ok": False,
            "pdf_path": None,
            "dual_path": None,
            "backend": backend,
            "command": cmd,
            "error": f"Exit code {proc.returncode}: {err_tail}",
        }

    mono_src, dual_src = _locate_generated_pdfs(work_dir, pdf_path.stem)
    final_pdf: Path | None = None
    final_dual: Path | None = None

    if mono_src and mono_src.exists():
        final_pdf = out_dir / f"{pdf_path.stem}_TiengViet.pdf"
        shutil.copy2(mono_src, final_pdf)

    if keep_dual and dual_src and dual_src.exists():
        final_dual = out_dir / f"{pdf_path.stem}_SongNgu.pdf"
        shutil.copy2(dual_src, final_dual)

    # Dọn thư mục tạm để bảo đảm nguyên tắc đầu ra sạch gọn
    shutil.rmtree(work_dir, ignore_errors=True)

    if final_pdf is None or not final_pdf.exists():
        log_tail = ((proc.stderr or "") + "\n" + (proc.stdout or "")).strip()[-800:]
        return {
            "ok": False,
            "pdf_path": None,
            "dual_path": final_dual,
            "backend": backend,
            "command": cmd,
            "error": (
                "Không tìm thấy tệp PDF đầu ra sau khi chạy Layout Engine."
                + (f" Log cuối:\n{log_tail}" if log_tail else "")
            ),
        }

    return {
        "ok": True,
        "pdf_path": final_pdf,
        "dual_path": final_dual,
        "backend": backend,
        "command": cmd,
        "error": None,
    }

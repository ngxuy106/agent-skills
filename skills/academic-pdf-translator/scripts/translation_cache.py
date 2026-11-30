"""
Academic PDF Translator v4.0 - Module: SQLite Translation Cache & Multi-Service Factory
Cung cấp cache SQLite thread-safe và bộ khởi tạo Translator cho Bing, Google, Gemini, Ollama.
"""

import os
import json
import time
import hashlib
import sqlite3
import threading
import urllib.request
from datetime import datetime, timezone
from pathlib import Path


def get_gemini_api_key(explicit_key: str | None = None) -> str | None:
    """Lấy GEMINI_API_KEY từ tham số, biến môi trường hoặc Windows Registry."""
    if explicit_key:
        return explicit_key
    key = os.environ.get("GEMINI_API_KEY")
    if key:
        return key
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Environment") as regkey:
            key, _ = winreg.QueryValueEx(regkey, "GEMINI_API_KEY")
            return key
    except Exception:
        return None


class TranslationCache:
    """Bộ nhớ đệm SQLite lưu kết quả dịch theo hash nội dung và từ điển."""

    def __init__(self, db_path: Path):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._conn = sqlite3.connect(str(self.db_path), check_same_thread=False)
        self._conn.execute(
            """
            CREATE TABLE IF NOT EXISTS translations (
                cache_key TEXT PRIMARY KEY,
                src_hash TEXT NOT NULL,
                service TEXT NOT NULL,
                lang_in TEXT NOT NULL,
                lang_out TEXT NOT NULL,
                translated TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        self._conn.commit()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

    @staticmethod
    def make_key(
        text: str,
        glossary_hash: str,
        service: str,
        lang_in: str,
        lang_out: str,
    ) -> str:
        """Tạo khóa SHA-256 duy nhất cho một đơn vị dịch."""
        raw = f"{service}|{lang_in}|{lang_out}|{glossary_hash}|{text}"
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()

    @staticmethod
    def hash_text(text: str) -> str:
        return hashlib.sha256(text.encode("utf-8")).hexdigest()

    def get(self, cache_key: str) -> str | None:
        with self._lock:
            cur = self._conn.execute(
                "SELECT translated FROM translations WHERE cache_key = ?",
                (cache_key,),
            )
            row = cur.fetchone()
            return row[0] if row else None

    def set(
        self,
        cache_key: str,
        src_hash: str,
        service: str,
        lang_in: str,
        lang_out: str,
        translated: str,
    ):
        now = datetime.now(timezone.utc).isoformat()
        with self._lock:
            self._conn.execute(
                """
                INSERT OR REPLACE INTO translations
                (cache_key, src_hash, service, lang_in, lang_out, translated, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (cache_key, src_hash, service, lang_in, lang_out, translated, now),
            )
            self._conn.commit()

    def close(self):
        with self._lock:
            if self._conn is not None:
                self._conn.close()
                self._conn = None


class GeminiRestTranslator:
    """Bộ dịch trực tiếp qua Gemini REST API, giữ nguyên placeholder và văn phong học thuật."""

    DEFAULT_MODEL = "gemini-3.8-flash"

    def __init__(
        self,
        lang_in: str = "en",
        lang_out: str = "vi",
        model: str | None = None,
        api_key: str | None = None,
    ):
        self.lang_in = lang_in
        self.lang_out = lang_out
        self.model = model or os.environ.get("ACADEMIC_TRANSLATOR_GEMINI_MODEL") or self.DEFAULT_MODEL
        self.api_key = get_gemini_api_key(api_key)
        if not self.api_key:
            raise ValueError("Chưa cấu hình GEMINI_API_KEY để sử dụng service 'gemini'.")

    def do_translate(self, text: str) -> str:
        if not text.strip():
            return text
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent"
        headers = {
            "Content-Type": "application/json",
            "x-goog-api-key": self.api_key,
        }
        prompt = (
            f"Translate the following technical/academic text from {self.lang_in} to {self.lang_out}.\n"
            "Rules:\n"
            "1. Keep ALL placeholder tokens like __GLOSS_0__, __MATH_0__, __CODE_0__ and batch delimiter === EXACTLY unchanged.\n"
            "2. Produce natural, accurate academic prose without extra commentary or markdown wrappers.\n\n"
            f"{text}"
        )
        payload = json.dumps(
            {
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {"temperature": 0.15, "maxOutputTokens": 4096},
            }
        ).encode("utf-8")

        last_err = None
        for attempt in range(3):
            try:
                req = urllib.request.Request(url, headers=headers, data=payload)
                with urllib.request.urlopen(req, timeout=45) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                return data["candidates"][0]["content"]["parts"][0]["text"].strip()
            except Exception as exc:
                last_err = exc
                time.sleep(2 ** attempt)
        raise RuntimeError(f"GeminiRestTranslator error ({self.model}): {last_err}")


def create_translator(
    service: str,
    lang_in: str = "en",
    lang_out: str = "vi",
    model: str | None = None,
    api_key: str | None = None,
):
    """Khởi tạo bộ dịch theo tên dịch vụ (lazy-import pdf2zh.translator)."""
    svc = (service or "bing").strip().lower()
    if svc == "gemini":
        return GeminiRestTranslator(
            lang_in=lang_in, lang_out=lang_out, model=model, api_key=api_key
        )

    import pdf2zh.translator as t

    if svc == "bing":
        return t.BingTranslator(
            lang_in=lang_in, lang_out=lang_out, model=None, ignore_cache=True
        )
    if svc == "google":
        return t.GoogleTranslator(
            lang_in=lang_in, lang_out=lang_out, model=None, ignore_cache=True
        )
    if svc == "ollama":
        return t.OllamaTranslator(
            lang_in=lang_in,
            lang_out=lang_out,
            model=model or "qwen2.5:7b",
            ignore_cache=True,
        )
    raise ValueError(
        f"Dịch vụ '{service}' không được hỗ trợ. Chọn trong: bing, google, gemini, ollama."
    )

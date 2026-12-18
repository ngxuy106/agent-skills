"""Configuration, domain taxonomy, paths, and curated open sources for tech-brief."""

from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Any

SKILL_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = Path(os.environ.get("TECH_BRIEF_DATA_DIR") or (Path.cwd() / ".workspace" / "tech_brief"))
RAW_CANDIDATES_PATH = DATA_DIR / "raw_candidates.json"
SOURCE_HEALTH_PATH = DATA_DIR / "source_health.json"
HTTP_CACHE_PATH = DATA_DIR / "http_cache.json"
SEEN_INDEX_PATH = DATA_DIR / "seen_index.json"
LOG_PATH = DATA_DIR / "tech_brief.log"
DEFAULT_OBSIDIAN_DIR = Path(
    os.environ.get("TECH_BRIEF_OBSIDIAN_DIR") or (DATA_DIR / "obsidian_export" / "Tech Briefs")
)

MAX_TOTAL_CANDIDATES = 40
MAX_SUMMARY_CHARS = 420
MAX_PAYLOAD_BYTES = 25000
FETCH_TIMEOUT_SEC = 12
SEEN_RETENTION_DAYS = 14
USER_AGENT = "TechBriefBot/1.0 (+local-personal-digest; Python-urllib)"

DOMAINS: dict[str, dict[str, Any]] = {
    "edge_ai": {
        "label": "Edge AI & TinyML / NPU",
        "priority": 1,
        "quota": 12,
        "keywords": (
            "edge ai",
            "tinyml",
            "npu",
            "quantization",
            "quantized",
            "gguf",
            "int4",
            "int8",
            "llama.cpp",
            "onnx",
            "litert",
            "tflite",
            "esp-dl",
            "stm32cube.ai",
            "jetson",
            "hailo",
            "ethos-u",
            "rk3588",
            "on-device",
            "slm",
            "small language model",
            "inference",
            "cmsis-nn",
            "executorch",
        ),
    },
    "ai_core": {
        "label": "AI & Mô hình nền tảng",
        "priority": 2,
        "quota": 8,
        "keywords": (
            "llm",
            "transformer",
            "agent",
            "benchmark",
            "training",
            "reasoning",
            "diffusion",
            "multimodal",
            "hugging face",
            "arxiv",
            "openai",
            "gemini",
            "anthropic",
        ),
    },
    "embedded_mcu": {
        "label": "Vi điều khiển & Nhúng",
        "priority": 3,
        "quota": 8,
        "keywords": (
            "stm32",
            "esp32",
            "esp-idf",
            "zephyr",
            "freertos",
            "rtos",
            "firmware",
            "microcontroller",
            "mcu",
            "cortex-m",
            "uart",
            "spi",
            "i2c",
            "can bus",
            "ble",
            "embedded",
            "bare-metal",
            "dma",
        ),
    },
    "pcb_hw": {
        "label": "Thiết kế PCB & Phần cứng",
        "priority": 4,
        "quota": 6,
        "keywords": (
            "pcb",
            "kicad",
            "schematic",
            "layout",
            "emc",
            "emi",
            "power supply",
            "buck",
            "ldo",
            "impedance",
            "gerber",
            "soldering",
            "oscilloscope",
            "hardware",
            "rf",
            "antenna",
        ),
    },
    "silicon_tech": {
        "label": "Bán dẫn & Kiến trúc lõi",
        "priority": 5,
        "quota": 6,
        "keywords": (
            "risc-v",
            "semiconductor",
            "silicon",
            "fpga",
            "asic",
            "verilog",
            "systemverilog",
            "chiplets",
            "tsmc",
            "cpu",
            "gpu",
            "isa",
            "cache",
            "simd",
        ),
    },
}

HOST_DELAYS_SEC: dict[str, float] = {
    "reddit": 1.1,
    "arxiv": 1.0,
    "github": 0.3,
}

SOURCES: list[dict[str, Any]] = [
    # 1. Edge AI / TinyML / NPU (Priority)
    {
        "id": "hf_blog",
        "name": "Hugging Face Blog",
        "url": "https://huggingface.co/blog/feed.xml",
        "kind": "rss",
        "domain": "edge_ai",
        "tier": "primary",
        "host_group": "huggingface",
    },
    {
        "id": "gh_llamacpp",
        "name": "llama.cpp Releases",
        "url": "https://github.com/ggml-org/llama.cpp/releases.atom",
        "kind": "atom",
        "domain": "edge_ai",
        "tier": "primary",
        "host_group": "github",
    },
    {
        "id": "gh_onnxruntime",
        "name": "ONNX Runtime Releases",
        "url": "https://github.com/microsoft/onnxruntime/releases.atom",
        "kind": "atom",
        "domain": "edge_ai",
        "tier": "primary",
        "host_group": "github",
    },
    {
        "id": "gh_esp_dl",
        "name": "Espressif ESP-DL Releases",
        "url": "https://github.com/espressif/esp-dl/releases.atom",
        "kind": "atom",
        "domain": "edge_ai",
        "tier": "primary",
        "host_group": "github",
    },
    {
        "id": "cnx_software",
        "name": "CNX Software",
        "url": "https://www.cnx-software.com/feed/",
        "kind": "rss",
        "domain": "edge_ai",
        "tier": "primary",
        "host_group": "cnx",
    },
    {
        "id": "arxiv_cs_ar",
        "name": "arXiv cs.AR (Hardware/NPU)",
        "url": "https://rss.arxiv.org/rss/cs.AR",
        "kind": "rss",
        "domain": "edge_ai",
        "tier": "primary",
        "host_group": "arxiv",
    },
    # 2. AI & Model Engineering
    {
        "id": "hf_daily_papers",
        "name": "Hugging Face Daily Papers",
        "url": "https://huggingface.co/api/daily_papers",
        "kind": "hf_papers",
        "domain": "ai_core",
        "tier": "primary",
        "host_group": "huggingface",
    },
    {
        "id": "hn_top",
        "name": "Hacker News (High Signal)",
        "url": "https://hn.algolia.com/api/v1/search_by_date?tags=story&numericFilters=points%3E80&hitsPerPage=30",
        "kind": "hn_api",
        "domain": "ai_core",
        "tier": "community",
        "host_group": "algolia",
    },
    {
        "id": "simon_willison",
        "name": "Simon Willison",
        "url": "https://simonwillison.net/atom/everything/",
        "kind": "atom",
        "domain": "ai_core",
        "tier": "primary",
        "host_group": "simonwillison",
    },
    {
        "id": "openai_news",
        "name": "OpenAI News",
        "url": "https://openai.com/news/rss.xml",
        "kind": "rss",
        "domain": "ai_core",
        "tier": "primary",
        "host_group": "openai",
    },
    {
        "id": "google_ai_blog",
        "name": "Google AI Blog",
        "url": "https://blog.google/technology/ai/rss/",
        "kind": "rss",
        "domain": "ai_core",
        "tier": "primary",
        "host_group": "google_blog",
    },
    # 3. MCU & Embedded Systems
    {
        "id": "memfault_interrupt",
        "name": "Memfault Interrupt",
        "url": "https://interrupt.memfault.com/feed.xml",
        "kind": "atom",
        "domain": "embedded_mcu",
        "tier": "primary",
        "host_group": "memfault",
    },
    {
        "id": "embedded_com",
        "name": "Embedded.com",
        "url": "https://www.embedded.com/feed/",
        "kind": "rss",
        "domain": "embedded_mcu",
        "tier": "primary",
        "host_group": "embedded_com",
    },
    {
        "id": "gh_zephyr",
        "name": "Zephyr RTOS Releases",
        "url": "https://github.com/zephyrproject-rtos/zephyr/releases.atom",
        "kind": "atom",
        "domain": "embedded_mcu",
        "tier": "primary",
        "host_group": "github",
    },
    {
        "id": "gh_espidf",
        "name": "ESP-IDF Releases",
        "url": "https://github.com/espressif/esp-idf/releases.atom",
        "kind": "atom",
        "domain": "embedded_mcu",
        "tier": "primary",
        "host_group": "github",
    },
    {
        "id": "rpi_news",
        "name": "Raspberry Pi News",
        "url": "https://www.raspberrypi.com/news/feed/",
        "kind": "rss",
        "domain": "embedded_mcu",
        "tier": "primary",
        "host_group": "rpi",
    },
    {
        "id": "reddit_embedded",
        "name": "r/embedded",
        "url": "https://www.reddit.com/r/embedded/hot.rss?limit=15",
        "kind": "rss",
        "domain": "embedded_mcu",
        "tier": "community",
        "host_group": "reddit",
    },
    {
        "id": "reddit_esp32",
        "name": "r/esp32",
        "url": "https://www.reddit.com/r/esp32/hot.rss?limit=15",
        "kind": "rss",
        "domain": "embedded_mcu",
        "tier": "community",
        "host_group": "reddit",
    },
    {
        "id": "reddit_stm32",
        "name": "r/stm32",
        "url": "https://www.reddit.com/r/stm32/hot.rss?limit=15",
        "kind": "rss",
        "domain": "embedded_mcu",
        "tier": "community",
        "host_group": "reddit",
    },
    # 4. PCB Design & Hardware
    {
        "id": "hackaday",
        "name": "Hackaday",
        "url": "https://hackaday.com/feed/",
        "kind": "rss",
        "domain": "pcb_hw",
        "tier": "primary",
        "host_group": "hackaday",
    },
    {
        "id": "kicad_blog",
        "name": "KiCad Blog",
        "url": "https://www.kicad.org/blog/index.xml",
        "kind": "rss",
        "domain": "pcb_hw",
        "tier": "primary",
        "host_group": "kicad",
    },
    {
        "id": "adafruit_blog",
        "name": "Adafruit Blog",
        "url": "https://blog.adafruit.com/feed/",
        "kind": "rss",
        "domain": "pcb_hw",
        "tier": "primary",
        "host_group": "adafruit",
    },
    {
        "id": "reddit_pcb",
        "name": "r/PrintedCircuitBoard",
        "url": "https://www.reddit.com/r/PrintedCircuitBoard/hot.rss?limit=15",
        "kind": "rss",
        "domain": "pcb_hw",
        "tier": "community",
        "host_group": "reddit",
    },
    # 5. Semiconductors & Core Engineering Tech
    {
        "id": "ieee_spectrum",
        "name": "IEEE Spectrum",
        "url": "https://spectrum.ieee.org/feeds/feed.rss",
        "kind": "rss",
        "domain": "silicon_tech",
        "tier": "primary",
        "host_group": "ieee",
    },
    {
        "id": "lobsters",
        "name": "Lobste.rs",
        "url": "https://lobste.rs/rss",
        "kind": "rss",
        "domain": "silicon_tech",
        "tier": "community",
        "host_group": "lobsters",
    },
    {
        "id": "chips_and_cheese",
        "name": "Chips and Cheese",
        "url": "https://chipsandcheese.com/feed/",
        "kind": "rss",
        "domain": "silicon_tech",
        "tier": "primary",
        "host_group": "chipsandcheese",
    },
    {
        "id": "riscv_blog",
        "name": "RISC-V International",
        "url": "https://riscv.org/feed/",
        "kind": "rss",
        "domain": "silicon_tech",
        "tier": "primary",
        "host_group": "riscv",
    },
]


def configure_utf8_console() -> None:
    """Configure UTF-8 stdout/stderr on Windows without failing on redirected streams."""
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except (OSError, ValueError):
                pass

#!/usr/bin/env python3
"""Telemetry helper: read real model, version, token usage, and rate limits
for OpenAI Codex and Google Antigravity without fabricating numbers."""

from __future__ import annotations

import datetime as dt
import json
import os
import re
import shutil
import subprocess
import tomllib
from pathlib import Path


def find_codex() -> str | None:
    found = shutil.which("codex")
    if found:
        return found
    if os.name == "nt":
        cmd = [
            "powershell",
            "-NoProfile",
            "-Command",
            "Get-AppxPackage -Name '*Codex*' | Sort-Object Version -Descending | ForEach-Object { $_.InstallLocation }",
        ]
        try:
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
            for line in res.stdout.splitlines():
                loc = line.strip()
                if loc:
                    exe = Path(loc) / "app" / "resources" / "codex.exe"
                    if exe.is_file():
                        return str(exe)
        except Exception:
            pass
    return None


def find_agy() -> str | None:
    found = shutil.which("agy")
    if found:
        return found
    if os.name == "nt":
        local = os.environ.get("LOCALAPPDATA", "")
        if local:
            exe = Path(local) / "agy" / "bin" / "agy.exe"
            if exe.is_file():
                return str(exe)
    else:
        exe = Path.home() / ".local" / "bin" / "agy"
        if exe.is_file():
            return str(exe)
    return None


def _run_ver(exe: str | None) -> str:
    if not exe:
        return ""
    try:
        r = subprocess.run([exe, "--version"], capture_output=True, text=True, timeout=10)
        return (r.stdout or r.stderr).strip().splitlines()[0].strip()
    except Exception:
        return ""


def _fmt_epoch(ts: int | float | None) -> str:
    if not ts:
        return ""
    try:
        return dt.datetime.fromtimestamp(float(ts)).astimezone().strftime("%H:%M %d/%m")
    except Exception:
        return ""


def read_codex_config() -> dict:
    cfg_path = Path.home() / ".codex" / "config.toml"
    out = {"model": "", "effort": "", "sandbox": ""}
    if not cfg_path.is_file():
        return out
    try:
        data = tomllib.loads(cfg_path.read_text(encoding="utf-8"))
        out["model"] = str(data.get("model") or "")
        out["effort"] = str(data.get("model_reasoning_effort") or "")
        out["sandbox"] = str(data.get("sandbox") or "")
    except Exception:
        pass
    return out


def read_codex_rollout_telemetry() -> dict:
    """Read latest real rate_limits and token usage from ~/.codex/sessions/**/rollout-*.jsonl."""
    result: dict = {
        "plan_type": "",
        "primary": None,
        "secondary": None,
        "last_tokens": None,
        "context_window": None,
        "rollout_updated": "",
    }
    sess_root = Path.home() / ".codex" / "sessions"
    if not sess_root.is_dir():
        return result
    try:
        files = sorted(sess_root.rglob("rollout-*.jsonl"), key=lambda p: p.stat().st_mtime, reverse=True)
    except Exception:
        return result

    for fpath in files[:5]:
        try:
            lines = fpath.read_text(encoding="utf-8", errors="replace").splitlines()
        except Exception:
            continue
        for line in reversed(lines):
            if "rate_limits" not in line and "token_count" not in line:
                continue
            try:
                obj = json.loads(line)
            except Exception:
                continue
            payload = obj.get("payload") if isinstance(obj.get("payload"), dict) else obj
            if not isinstance(payload, dict):
                continue
            rl = payload.get("rate_limits")
            info = payload.get("info")
            if isinstance(rl, dict):
                result["plan_type"] = str(rl.get("plan_type") or "")
                prim = rl.get("primary")
                if isinstance(prim, dict):
                    result["primary"] = {
                        "used_percent": prim.get("used_percent"),
                        "window_minutes": prim.get("window_minutes"),
                        "resets_at": _fmt_epoch(prim.get("resets_at")),
                    }
                sec = rl.get("secondary")
                if isinstance(sec, dict):
                    result["secondary"] = {
                        "used_percent": sec.get("used_percent"),
                        "window_minutes": sec.get("window_minutes"),
                        "resets_at": _fmt_epoch(sec.get("resets_at")),
                    }
            if isinstance(info, dict):
                result["last_tokens"] = info.get("total_token_usage")
                result["context_window"] = info.get("model_context_window")
            if result["primary"] or result["last_tokens"]:
                result["rollout_updated"] = _fmt_epoch(fpath.stat().st_mtime)
                return result
    return result


def list_agy_models(agy_exe: str | None) -> list[dict]:
    if not agy_exe:
        return []
    try:
        r = subprocess.run([agy_exe, "models"], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=15)
        items = []
        for line in (r.stdout or "").splitlines():
            line = line.strip()
            if "\t" in line:
                mid, label = line.split("\t", 1)
                items.append({"id": mid.strip(), "label": label.strip()})
        return items
    except Exception:
        return []


def read_agy_settings() -> dict:
    for p in (
        Path.home() / ".gemini" / "antigravity-cli" / "settings.json",
        Path.home() / ".gemini" / "antigravity" / "settings.json",
    ):
        if p.is_file():
            try:
                data = json.loads(p.read_text(encoding="utf-8"))
                return {"model": str(data.get("model") or ""), "effort": str(data.get("effort") or "")}
            except Exception:
                pass
    return {"model": "", "effort": ""}


def parse_codex_stream_tokens(text: str) -> int | None:
    m = re.search(r"tokens used\s+([\d,]+)", text, flags=re.I)
    if m:
        try:
            return int(m.group(1).replace(",", ""))
        except Exception:
            return None
    return None


def collect_telemetry(include_models: bool = True) -> dict:
    codex_exe = find_codex()
    agy_exe = find_agy()
    codex_cfg = read_codex_config()
    codex_rl = read_codex_rollout_telemetry()
    agy_cfg = read_agy_settings()
    agy_models = list_agy_models(agy_exe) if include_models else []
    return {
        "codex": {
            "ok": bool(codex_exe),
            "path": codex_exe or "",
            "version": _run_ver(codex_exe),
            "model": codex_cfg["model"] or "default",
            "effort": codex_cfg["effort"] or "default",
            "sandbox": codex_cfg["sandbox"] or "",
            "plan_type": codex_rl["plan_type"],
            "quota_5h": codex_rl["primary"],
            "quota_7d": codex_rl["secondary"],
            "session_tokens": codex_rl["last_tokens"],
            "context_window": codex_rl["context_window"],
            "rollout_updated": codex_rl["rollout_updated"],
        },
        "antigravity": {
            "ok": bool(agy_exe),
            "path": agy_exe or "",
            "version": _run_ver(agy_exe),
            "model": agy_cfg["model"] or "default (auto)",
            "effort": agy_cfg["effort"] or "default",
            "models": agy_models,
            "quota_note": "CLI chưa lộ % quota tổng; xem chi tiết bằng /usage trong agy",
        },
    }

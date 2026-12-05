#!/usr/bin/env python3
"""Local Web-Desktop Server for /AI Conversation Monitor (Antigravity <-> Codex).
Reads global ~/.agent-relay/sessions — only conversations where /AI was invoked."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import threading
import time
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

UI_DIR = Path(__file__).resolve().parent
SCRIPTS_DIR = UI_DIR.parent / "scripts"
RELAY_PY = SCRIPTS_DIR / "relay.py"

sys.path.insert(0, str(SCRIPTS_DIR))
import relay  # noqa: E402
import telemetry  # noqa: E402


class JobManager:
    def __init__(self) -> None:
        self.lock = threading.Lock()
        self.proc: subprocess.Popen | None = None
        self.info: dict = {
            "running": False,
            "conv_id": "",
            "from": "",
            "agent": "",
            "mode": "",
            "model": "",
            "started_at": 0.0,
            "last_exit": None,
            "last_error": "",
        }

    def snapshot(self) -> dict:
        with self.lock:
            snap = dict(self.info)
            snap["elapsed_s"] = round(time.time() - snap["started_at"], 1) if snap["running"] else 0.0
            return snap

    def start(self, conv_id: str, sender: str, agent: str, mode: str, model: str, cmd: list[str]) -> tuple[bool, str]:
        with self.lock:
            if self.info["running"]:
                return False, "Đang có lượt gọi khác chạy. Vui lòng đợi hoặc bấm Hủy."
            self.info.update({
                "running": True,
                "conv_id": conv_id,
                "from": sender,
                "agent": agent,
                "mode": mode,
                "model": model,
                "started_at": time.time(),
                "last_exit": None,
                "last_error": "",
            })
            self.proc = subprocess.Popen(
                cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace"
            )
            proc = self.proc

        def _wait() -> None:
            _out, err = proc.communicate()
            with self.lock:
                self.info["running"] = False
                self.info["last_exit"] = proc.returncode
                self.info["last_error"] = (err or "").strip()[-2000:]
                self.proc = None

        threading.Thread(target=_wait, daemon=True).start()
        return True, "Started"

    def cancel(self, expected_conv_id: str = "") -> tuple[bool, str]:
        with self.lock:
            if not (self.proc and self.info["running"]):
                return False, "Không có lượt nào đang chạy."
            if expected_conv_id and expected_conv_id != self.info["conv_id"]:
                return False, "Lượt đang chạy thuộc cuộc hội thoại khác."
            proc = self.proc
        try:
            if sys.platform == "win32":
                r = subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"], capture_output=True, text=True, timeout=10)
                ok = r.returncode == 0 or proc.poll() is not None
            else:
                proc.terminate()
                ok = True
        except Exception as exc:
            return False, f"Không dừng được tiến trình: {exc}"
        with self.lock:
            if ok:
                self.info["last_error"] = "Đã hủy theo yêu cầu người dùng."
        return ok, ("Đã hủy lượt đang chạy." if ok else "Không xác nhận được việc dừng tiến trình.")


JOBS = JobManager()
DOCTOR_CACHE: dict = {"ts": 0.0, "models_ts": 0.0, "models": [], "data": None}


def get_doctor(force: bool = False) -> dict:
    now = time.time()
    if not force and DOCTOR_CACHE["data"] and (now - DOCTOR_CACHE["ts"] < 15):
        return DOCTOR_CACHE["data"]
    need_models = force or (not DOCTOR_CACHE["models"]) or (now - DOCTOR_CACHE["models_ts"] > 300)
    data = telemetry.collect_telemetry(include_models=need_models)
    if need_models:
        DOCTOR_CACHE["models"] = data["antigravity"].get("models", [])
        DOCTOR_CACHE["models_ts"] = now
    else:
        data["antigravity"]["models"] = DOCTOR_CACHE["models"]
    DOCTOR_CACHE["ts"] = now
    DOCTOR_CACHE["data"] = data
    return data


def read_conv_payload(conv_id: str | None) -> dict:
    cid = conv_id if (conv_id and conv_id != "current") else relay.get_current_id()
    if not cid or not relay.conv_path(cid).is_file():
        return {"exists": False, "conversation": None, "live_log": "", "job": JOBS.snapshot()}
    conv = relay.normalize_conv(json.loads(relay.conv_path(cid).read_text(encoding="utf-8")))
    lf = relay.live_log_path(cid)
    live = lf.read_text(encoding="utf-8", errors="replace")[-12000:] if lf.is_file() else ""
    return {"exists": True, "conversation": conv, "live_log": live, "job": JOBS.snapshot()}


def run_relay_sync(args: list[str]) -> tuple[int, str, str]:
    r = subprocess.run([sys.executable, str(RELAY_PY), *args], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30)
    return r.returncode, r.stdout.strip(), r.stderr.strip()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt: str, *args) -> None:
        pass

    def _json(self, payload: dict, status: int = 200) -> None:
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def _read_body(self) -> dict:
        n = int(self.headers.get("Content-Length", "0") or "0")
        return json.loads((self.rfile.read(n) if n > 0 else b"{}").decode("utf-8"))

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        qs = parse_qs(parsed.query)
        if parsed.path in ("/", "/index.html"):
            f = UI_DIR / "index.html"
            if not f.is_file():
                self._json({"error": "index.html missing"}, 404)
                return
            raw = f.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
            return

        if parsed.path == "/api/doctor":
            self._json(get_doctor(force=qs.get("force", ["0"])[0] == "1"))
            return

        if parsed.path == "/api/conversations":
            self._json({"conversations": relay.list_conversations(), "current_id": relay.get_current_id()})
            return

        if parsed.path == "/api/conversation":
            cid = qs.get("id", ["current"])[0]
            self._json(read_conv_payload(cid))
            return

        self._json({"error": "Not found"}, HTTPStatus.NOT_FOUND)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        origin = (self.headers.get("Origin") or "").strip()
        if origin and not origin.startswith(("http://127.0.0.1:", "http://localhost:")):
            self._json({"error": "Origin không hợp lệ (chỉ cho phép localhost)."}, 403)
            return
        if "application/json" not in (self.headers.get("Content-Type") or "").lower():
            self._json({"error": "Content-Type phải là application/json."}, 415)
            return
        try:
            body = self._read_body()
        except Exception as exc:
            self._json({"error": f"JSON lỗi: {exc}"}, 400)
            return

        if parsed.path == "/api/cancel":
            ok, msg = JOBS.cancel(expected_conv_id=str(body.get("conv_id") or ""))
            self._json({"ok": ok, "message": msg, "job": JOBS.snapshot()}, 200 if ok else 409)
            return

        if parsed.path == "/api/conversation/new":
            title = str(body.get("title") or "").strip() or "Hội thoại /AI mới"
            cwd = str(body.get("cwd") or r"C:\New folder\github").strip()
            if not Path(cwd).is_dir():
                self._json({"error": f"Thư mục không tồn tại: {cwd}"}, 400)
                return
            args = ["start", "--title", title, "--cwd", cwd, "--orchestrator", str(body.get("orchestrator") or "antigravity")]
            if body.get("prompt"):
                args.extend(["--prompt", str(body["prompt"]).strip()])
            rc, out, err = run_relay_sync(args)
            cid = relay.get_current_id()
            self._json({"ok": rc == 0, "stdout": out, "stderr": err, "conv_id": cid, "data": read_conv_payload(cid)}, 200 if rc == 0 else 400)
            return

        if parsed.path == "/api/swap":
            cid = str(body.get("conv_id") or "current")
            args = ["swap", "--conv", cid]
            if body.get("reason"):
                args.extend(["--reason", str(body["reason"]).strip()])
            rc, out, err = run_relay_sync(args)
            self._json({"ok": rc == 0, "stdout": out, "stderr": err, "data": read_conv_payload(cid)}, 200 if rc == 0 else 400)
            return

        if parsed.path == "/api/ask":
            cid = str(body.get("conv_id") or relay.get_current_id())
            if not cid or not relay.conv_path(cid).is_file():
                self._json({"error": "Chưa có cuộc hội thoại /AI nào."}, 400)
                return
            target = str(body.get("to") or "codex")
            sender = str(body.get("from") or ("codex" if target == "antigravity" else "antigravity"))
            mode = str(body.get("mode") or "review")
            model = str(body.get("model") or "").strip()
            prompt = str(body.get("prompt") or "").strip()
            if not prompt:
                self._json({"error": "Vui lòng nhập nội dung muốn gửi."}, 400)
                return
            pfile = relay.sessions_dir() / f"{cid}.ui-prompt-{int(time.time())}.txt"
            pfile.write_text(prompt, encoding="utf-8")
            cmd = [sys.executable, str(RELAY_PY), "ask", "--conv", cid, "--from", sender, "--to", target, "--mode", mode, "--prompt-file", str(pfile)]
            if model:
                cmd.extend(["--model", model])
            if body.get("effort"):
                cmd.extend(["--effort", str(body["effort"])])
            if body.get("diff"):
                cmd.append("--diff")
            ok, msg = JOBS.start(cid, sender, target, mode, model, cmd)
            self._json({"ok": ok, "message": msg, "job": JOBS.snapshot()}, 200 if ok else 409)
            return

        self._json({"error": "Not found"}, HTTPStatus.NOT_FOUND)


def main() -> int:
    relay.configure_stdio()
    p = argparse.ArgumentParser(description="/AI Conversation Monitor Server")
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=8765)
    args = p.parse_args()
    srv = ThreadingHTTPServer((args.host, args.port), Handler)
    print(f"/AI Conversation Monitor running at http://{args.host}:{args.port}", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

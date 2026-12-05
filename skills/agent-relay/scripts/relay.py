#!/usr/bin/env python3
"""Global /AI Conversation Relay for Antigravity (agy) and OpenAI Codex (codex).
Only tracks conversations explicitly started via /AI (stored in ~/.agent-relay/sessions)."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import subprocess
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import telemetry  # noqa: E402

AGENTS = ("antigravity", "codex")
MAX_DIFF_CHARS = 16000


def now_iso() -> str:
    return dt.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S")


def configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def store_root() -> Path:
    root = Path.home() / ".agent-relay"
    (root / "sessions").mkdir(parents=True, exist_ok=True)
    return root


def sessions_dir() -> Path:
    return store_root() / "sessions"


def current_file() -> Path:
    return store_root() / "current.json"


def conv_path(conv_id: str) -> Path:
    return sessions_dir() / f"{conv_id}.json"


def live_log_path(conv_id: str) -> Path:
    return sessions_dir() / f"{conv_id}.live.log"


def get_current_id() -> str:
    cf = current_file()
    if cf.is_file():
        try:
            cid = str(json.loads(cf.read_text(encoding="utf-8")).get("current_id") or "")
            if cid and conv_path(cid).is_file():
                return cid
        except Exception:
            pass
    files = sorted(sessions_dir().glob("conv-*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
    return files[0].stem if files else ""


def set_current_id(conv_id: str) -> None:
    current_file().write_text(json.dumps({"current_id": conv_id, "updated_at": now_iso()}, indent=2), encoding="utf-8")


def normalize_conv(c: dict) -> dict:
    c.setdefault("events", [])
    c.setdefault("usage", {
        "antigravity": {"calls": 0, "total_tokens": 0, "last_model": ""},
        "codex": {"calls": 0, "total_tokens": 0, "last_model": ""},
    })
    c.setdefault("active_run", {"running": False, "agent": "", "from": "", "mode": "", "model": "", "started_at": "", "prompt": ""})
    return c


def load_conv(conv_id: str | None = None) -> dict:
    cid = conv_id if (conv_id and conv_id != "current") else get_current_id()
    if not cid:
        raise SystemExit("ERROR: Chưa có cuộc hội thoại /AI nào. Hãy chạy 'start' hoặc gõ /AI trước.")
    cp = conv_path(cid)
    if not cp.is_file():
        raise SystemExit(f"ERROR: Không tìm thấy cuộc hội thoại '{cid}'.")
    return normalize_conv(json.loads(cp.read_text(encoding="utf-8")))


def save_conv(conv: dict) -> None:
    conv = normalize_conv(conv)
    conv["updated_at"] = now_iso()
    conv_path(conv["id"]).write_text(json.dumps(conv, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    set_current_id(conv["id"])


def list_conversations(limit: int = 30) -> list[dict]:
    items = []
    for f in sorted(sessions_dir().glob("conv-*.json"), key=lambda p: p.stat().st_mtime, reverse=True)[:limit]:
        try:
            c = normalize_conv(json.loads(f.read_text(encoding="utf-8")))
            items.append({
                "id": c["id"],
                "title": c.get("title", c["id"]),
                "cwd": c.get("cwd", ""),
                "orchestrator": c.get("orchestrator", "antigravity"),
                "worker": c.get("worker", "codex"),
                "created_at": c.get("created_at", ""),
                "updated_at": c.get("updated_at", ""),
                "event_count": len(c.get("events", [])),
                "running": bool((c.get("active_run") or {}).get("running")),
                "running_agent": (c.get("active_run") or {}).get("agent", ""),
            })
        except Exception:
            continue
    return items


def cmd_doctor(args: argparse.Namespace) -> int:
    info = telemetry.collect_telemetry(include_models=False)
    if args.json:
        print(json.dumps(info, indent=2, ensure_ascii=False))
        return 0 if (info["codex"]["ok"] and info["antigravity"]["ok"]) else 1
    cx, ag = info["codex"], info["antigravity"]
    print(f"codex:       {cx['version']} [{cx['plan_type'] or 'unknown'}] | model={cx['model']} effort={cx['effort']}")
    if cx["quota_5h"]:
        print(f"  quota 5h:  {cx['quota_5h']['used_percent']}% used (reset {cx['quota_5h']['resets_at']})")
    if cx["quota_7d"]:
        print(f"  quota 7d:  {cx['quota_7d']['used_percent']}% used (reset {cx['quota_7d']['resets_at']})")
    print(f"antigravity: agy {ag['version']} | model={ag['model']}")
    return 0 if (cx["ok"] and ag["ok"]) else 1


def cmd_start(args: argparse.Namespace) -> int:
    cwd = str(Path(args.cwd).resolve()) if args.cwd else str(Path.cwd().resolve())
    orch = args.orchestrator
    worker = "codex" if orch == "antigravity" else "antigravity"
    now = now_iso()
    cid = "conv-" + dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    conv = normalize_conv({
        "id": cid,
        "title": args.title.strip(),
        "cwd": cwd,
        "orchestrator": orch,
        "worker": worker,
        "created_at": now,
        "updated_at": now,
        "events": [],
    })
    if args.prompt:
        conv["events"].append({
            "id": 1,
            "ts": now,
            "agent": "user",
            "to": "both",
            "kind": "user_prompt",
            "text": args.prompt.strip(),
        })
    save_conv(conv)
    print(f"OK: Started {cid} | cwd={cwd} | Nhạc trưởng={orch} | Người làm={worker}")
    return 0


def cmd_list(_args: argparse.Namespace) -> int:
    cur = get_current_id()
    for c in list_conversations():
        mark = "*" if c["id"] == cur else " "
        print(f"{mark} {c['id']} | {c['updated_at']} | {c['orchestrator']}->{c['worker']} | ({c['event_count']} sự kiện) | {c['title']}")
    return 0


def cmd_log(args: argparse.Namespace) -> int:
    conv = load_conv(args.conv)
    text = Path(args.text_file).read_text(encoding="utf-8").strip() if args.text_file else (args.text or "").strip()
    if not text:
        raise SystemExit("ERROR: Provide --text or --text-file.")
    ev = {
        "id": len(conv["events"]) + 1,
        "ts": now_iso(),
        "agent": args.agent,
        "to": args.to or "",
        "kind": args.kind,
        "text": text,
    }
    conv["events"].append(ev)
    save_conv(conv)
    print(f"OK: Logged event #{ev['id']} ({args.agent}/{args.kind}) in {conv['id']}")
    return 0


def cmd_swap(args: argparse.Namespace) -> int:
    conv = load_conv(args.conv)
    old_o, old_w = conv["orchestrator"], conv["worker"]
    new_o = args.orchestrator or old_w
    new_w = "codex" if new_o == "antigravity" else "antigravity"
    conv["orchestrator"] = new_o
    conv["worker"] = new_w
    reason = f" — {args.reason}" if args.reason else ""
    conv["events"].append({
        "id": len(conv["events"]) + 1,
        "ts": now_iso(),
        "agent": "system",
        "to": "both",
        "kind": "swap",
        "text": f"Đổi vai: Nhạc trưởng {old_o} → {new_o} | Người làm {old_w} → {new_w}{reason}",
    })
    save_conv(conv)
    print(f"OK: {conv['id']} | Nhạc trưởng={new_o} | Người làm={new_w}")
    return 0


def _stream_process(cmd: list[str], cwd: Path, live_file: Path, timeout_s: int, stdin_text: str | None = None) -> tuple[int, str, str]:
    proc = subprocess.Popen(
        cmd,
        cwd=str(cwd),
        stdin=subprocess.PIPE if stdin_text is not None else None,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
        bufsize=1,
    )
    if stdin_text is not None and proc.stdin is not None:
        try:
            proc.stdin.write(stdin_text)
            proc.stdin.close()
        except Exception:
            pass
    out_chunks: list[str] = []
    err_chunks: list[str] = []
    lock = threading.Lock()

    def _pump(stream, bucket: list[str], tag: str) -> None:
        if stream is None:
            return
        for line in iter(stream.readline, ""):
            bucket.append(line)
            with lock:
                with live_file.open("a", encoding="utf-8", errors="replace") as lf:
                    lf.write(f"[{tag}] {line}")
        stream.close()

    t1 = threading.Thread(target=_pump, args=(proc.stdout, out_chunks, "OUT"), daemon=True)
    t2 = threading.Thread(target=_pump, args=(proc.stderr, err_chunks, "ERR"), daemon=True)
    t1.start()
    t2.start()
    try:
        rc = proc.wait(timeout=timeout_s)
    except subprocess.TimeoutExpired:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()
        rc = 124
        with lock:
            with live_file.open("a", encoding="utf-8", errors="replace") as lf:
                lf.write(f"[TIMEOUT] Quá {timeout_s}s\n")
    t1.join(timeout=3)
    t2.join(timeout=3)
    return rc, "".join(out_chunks), "".join(err_chunks)


def _build_prompt(conv: dict, cwd: Path, args: argparse.Namespace, target: str) -> tuple[str, str]:
    raw = Path(args.prompt_file).read_text(encoding="utf-8").strip() if args.prompt_file else (args.prompt or "").strip()
    if not raw:
        raise SystemExit("ERROR: Provide --prompt or --prompt-file.")
    mode_guard = (
        "CHẾ ĐỘ CHỈ ĐỌC (REVIEW): Không sửa bất kỳ file nào. Trả lời ngắn gọn, rõ ràng bằng tiếng Việt."
        if args.mode == "review"
        else "CHẾ ĐỘ THỰC THI (WORK): Chỉ sửa đúng phạm vi yêu cầu, kiểm chứng thực tế rồi báo cáo ngắn gọn."
    )
    parts = [
        f"[/AI CONVERSATION: {conv['title']} ({conv['id']})]",
        f"Vai hiện tại: Nhạc trưởng={conv['orchestrator']} | Người làm={conv['worker']}. Bạn là {target}.",
        mode_guard,
        "QUY TẮC CHỐNG LẶP: Không tự gọi ngược lại relay.py, agy hay codex.",
        "",
        "YÊU CẦU:",
        raw,
    ]
    if args.files:
        parts.extend(["", "FILE LIÊN QUAN: " + ", ".join(args.files)])
    if args.diff:
        dr = subprocess.run(["git", "diff"], cwd=str(cwd), capture_output=True, text=True, encoding="utf-8", errors="replace")
        dt_txt = dr.stdout.strip()
        if dt_txt:
            if len(dt_txt) > MAX_DIFF_CHARS:
                dt_txt = dt_txt[:MAX_DIFF_CHARS] + "\n... [DIFF TRUNCATED]"
            parts.extend(["", "GIT DIFF:", "```diff", dt_txt, "```"])
    return raw, "\n".join(parts) + "\n"


def cmd_ask(args: argparse.Namespace) -> int:
    conv = load_conv(args.conv)
    cwd = Path(args.cwd or conv.get("cwd") or Path.cwd()).resolve()
    target = args.to
    sender = args.sender or ("codex" if target == "antigravity" else "antigravity")
    raw_prompt, full_prompt = _build_prompt(conv, cwd, args, target)

    # Record outgoing request immediately so UI shows what was asked
    conv["events"].append({
        "id": len(conv["events"]) + 1,
        "ts": now_iso(),
        "agent": sender,
        "to": target,
        "kind": "handoff",
        "mode": args.mode,
        "effort": args.effort or "default",
        "text": raw_prompt,
    })
    conv["active_run"] = {
        "running": True,
        "from": sender,
        "agent": target,
        "mode": args.mode,
        "model": args.model or "",
        "effort": args.effort or "",
        "started_at": now_iso(),
        "prompt": raw_prompt[:300],
    }
    save_conv(conv)

    live_file = live_log_path(conv["id"])
    live_file.write_text(
        f"=== {now_iso()} | {sender} -> {target} | mode={args.mode} | model={args.model or 'default'} | effort={args.effort or 'default'} ===\n",
        encoding="utf-8",
    )
    t0 = time.time()
    rc = 1
    reply = ""
    used_model = args.model or ""
    tokens: dict = {}

    try:
        if target == "codex":
            exe = telemetry.find_codex()
            if not exe:
                raise SystemExit("ERROR: codex.exe not found.")
            out_tmp = sessions_dir() / f"{conv['id']}.last.md"
            if out_tmp.exists():
                out_tmp.unlink()
            sandbox = "read-only" if args.mode == "review" else "workspace-write"
            cmd = [exe, "exec", "--sandbox", sandbox, "--skip-git-repo-check", "-C", str(cwd), "-o", str(out_tmp)]
            if args.model:
                cmd.extend(["-m", args.model])
            if args.effort:
                cmd.extend(["-c", f'model_reasoning_effort="{args.effort}"'])
            cmd.append("-")
            rc, out_txt, err_txt = _stream_process(cmd, cwd, live_file, args.timeout, stdin_text=full_prompt)
            reply = out_tmp.read_text(encoding="utf-8", errors="replace").strip() if out_tmp.exists() else ""
            if out_tmp.exists():
                out_tmp.unlink(missing_ok=True)
            if not reply:
                reply = (out_txt or err_txt).strip()
            tok = telemetry.parse_codex_stream_tokens(err_txt + "\n" + out_txt)
            if tok:
                tokens = {"total": tok}
            used_model = args.model or telemetry.read_codex_config().get("model") or "default"
        else:
            exe = telemetry.find_agy()
            if not exe:
                raise SystemExit("ERROR: agy.exe not found.")
            agy_mode = "plan" if args.mode == "review" else "accept-edits"
            pfile = sessions_dir() / f"{conv['id']}.prompt.tmp.md"
            pfile.write_text(full_prompt, encoding="utf-8")
            cli_prompt = full_prompt if len(full_prompt) <= 3500 else f"Đọc và làm theo chỉ dẫn trong file: {pfile}"
            cmd = [exe, "--mode", agy_mode, "--sandbox", "--output-format", "json", "--print-timeout", f"{args.timeout}s"]
            if args.model:
                cmd.extend(["--model", args.model])
            if args.effort:
                cmd.extend(["--effort", args.effort])
            cmd.extend(["-p", cli_prompt])
            rc, out_txt, err_txt = _stream_process(cmd, cwd, live_file, args.timeout + 20)
            pfile.unlink(missing_ok=True)
            try:
                j = json.loads(out_txt.strip())
                reply = str(j.get("response") or "").strip()
                u = j.get("usage") or {}
                if isinstance(u, dict) and u:
                    tokens = {
                        "total": u.get("total_tokens"),
                        "input": u.get("input_tokens"),
                        "output": u.get("output_tokens"),
                        "thinking": u.get("thinking_tokens"),
                    }
            except Exception:
                reply = out_txt.strip() or err_txt.strip()
            used_model = args.model or telemetry.read_agy_settings().get("model") or "default (auto)"
    finally:
        conv = load_conv(conv["id"])
        conv["active_run"] = {"running": False, "agent": "", "from": "", "mode": "", "model": "", "started_at": "", "prompt": ""}

    dur = round(time.time() - t0, 1)
    au = conv["usage"].setdefault(target, {"calls": 0, "total_tokens": 0, "last_model": ""})
    au["calls"] = int(au.get("calls", 0)) + 1
    au["total_tokens"] = int(au.get("total_tokens", 0)) + int((tokens or {}).get("total") or 0)
    au["last_model"] = used_model

    conv["events"].append({
        "id": len(conv["events"]) + 1,
        "ts": now_iso(),
        "agent": target,
        "to": sender,
        "kind": "reply",
        "mode": args.mode,
        "model": used_model,
        "effort": args.effort or "default",
        "duration_s": dur,
        "tokens": tokens,
        "exit_code": rc,
        "text": reply or f"(Không có phản hồi, exit={rc})",
    })
    save_conv(conv)
    print(f"=== {target.upper()} ({used_model}, {dur}s, exit={rc}) ===")
    print(reply)
    return rc


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="/AI Conversation Relay for Antigravity & Codex")
    sub = p.add_subparsers(dest="cmd", required=True)

    p_doc = sub.add_parser("doctor", help="Check CLI, model and real quota telemetry")
    p_doc.add_argument("--json", action="store_true")

    p_st = sub.add_parser("start", help="Start a new /AI conversation")
    p_st.add_argument("--title", required=True)
    p_st.add_argument("--cwd", default="")
    p_st.add_argument("--orchestrator", choices=AGENTS, default="antigravity")
    p_st.add_argument("--prompt", default="")

    sub.add_parser("list", help="List /AI conversations")

    p_log = sub.add_parser("log", help="Log what an agent is doing or completed in the conversation")
    p_log.add_argument("--conv", default="current")
    p_log.add_argument("--agent", choices=("user", "antigravity", "codex", "system"), required=True)
    p_log.add_argument("--to", default="")
    p_log.add_argument("--kind", choices=("user_prompt", "work", "result", "note"), default="work")
    p_log.add_argument("--text", default="")
    p_log.add_argument("--text-file", default="")

    p_sw = sub.add_parser("swap", help="Swap Orchestrator <-> Worker")
    p_sw.add_argument("--conv", default="current")
    p_sw.add_argument("--orchestrator", choices=AGENTS)
    p_sw.add_argument("--reason", default="")

    p_ask = sub.add_parser("ask", help="Send a scoped request from one agent to the other")
    p_ask.add_argument("--conv", default="current")
    p_ask.add_argument("--cwd", default="")
    p_ask.add_argument("--from", dest="sender", choices=("user", "antigravity", "codex"), default="")
    p_ask.add_argument("--to", choices=AGENTS, required=True)
    p_ask.add_argument("--mode", choices=("review", "work"), default="review")
    p_ask.add_argument("--model", default="")
    p_ask.add_argument("--effort", choices=("low", "medium", "high"))
    p_ask.add_argument("--files", nargs="*")
    p_ask.add_argument("--diff", action="store_true")
    p_ask.add_argument("--prompt", default="")
    p_ask.add_argument("--prompt-file", default="")
    p_ask.add_argument("--timeout", type=int, default=300)
    return p


def main() -> int:
    configure_stdio()
    args = build_parser().parse_args()
    return {
        "doctor": cmd_doctor,
        "start": cmd_start,
        "list": cmd_list,
        "log": cmd_log,
        "swap": cmd_swap,
        "ask": cmd_ask,
    }[args.cmd](args)


if __name__ == "__main__":
    raise SystemExit(main())

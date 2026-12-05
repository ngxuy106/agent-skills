#!/usr/bin/env python3
"""Windows-safe wrapper for graphify CLI (PyPI: graphifyy).
Handles user-scripts path lookup, UTF-8 encoding, safe Obsidian export isolation,
and real output verification."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import sysconfig
from pathlib import Path


def configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def find_graphify() -> str | None:
    found = shutil.which("graphify")
    if found:
        return found
    candidates = []
    for scheme in ("nt_user", "posix_user", "nt", "posix_prefix"):
        try:
            sdir = sysconfig.get_path("scripts", scheme)
            if sdir:
                candidates.append(Path(sdir))
        except Exception:
            pass
    for cdir in candidates:
        for name in ("graphify.exe", "graphify"):
            p = cdir / name
            if p.is_file():
                return str(p)
    return None


def detect_obsidian_vault() -> Path | None:
    appdata = os.environ.get("APPDATA", "")
    if appdata:
        cfg = Path(appdata) / "obsidian" / "obsidian.json"
        if cfg.is_file():
            try:
                data = json.loads(cfg.read_text(encoding="utf-8"))
                vaults = data.get("vaults") or {}
                if isinstance(vaults, dict) and vaults:
                    ordered = sorted(vaults.values(), key=lambda v: (bool(v.get("open")), v.get("ts", 0)), reverse=True)
                    for item in ordered:
                        vp = Path(str(item.get("path") or ""))
                        if vp.is_dir():
                            return vp
            except Exception:
                pass
    fallback = Path(r"C:\New folder\Obidian_emhuy")
    return fallback if fallback.is_dir() else None


def safe_slug(name: str) -> str:
    slug = re.sub(r"[^A-Za-z0-9._-]+", "_", name.strip()).strip("._-")
    return slug or "project"


def run_cli(args: list[str], cwd: Path | None = None, timeout: int = 300) -> subprocess.CompletedProcess:
    exe = find_graphify()
    if not exe:
        raise SystemExit("ERROR: graphify.exe not found. Run: python -m pip install --user graphifyy")
    env = os.environ.copy()
    env["PYTHONUTF8"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    return subprocess.run(
        [exe, *args],
        cwd=str(cwd) if cwd else None,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
    )


def graph_file_for(project_dir: Path) -> Path:
    return project_dir / "graphify-out" / "graph.json"


def report_file_for(project_dir: Path) -> Path:
    return project_dir / "graphify-out" / "GRAPH_REPORT.md"


def cmd_doctor(_args: argparse.Namespace) -> int:
    exe = find_graphify()
    vault = detect_obsidian_vault()
    print(f"graphify:       {exe or 'MISSING'}")
    if exe:
        r = run_cli(["--version"], timeout=15)
        print(f"version:        {(r.stdout or r.stderr).strip()}")
    print(f"obsidian_vault: {vault or 'NOT_FOUND'}")
    return 0 if exe else 1


def cmd_build(args: argparse.Namespace) -> int:
    pdir = Path(args.dir).resolve()
    if not pdir.is_dir():
        raise SystemExit(f"ERROR: Directory not found: {pdir}")
    gfile = graph_file_for(pdir)
    if gfile.is_file() and not args.force:
        cli_args = ["update", "."]
    else:
        cli_args = ["extract", ".", "--code-only"]
        if args.force:
            cli_args.append("--force")

    print(f"[graphify] Running: graphify {' '.join(cli_args)} (cwd={pdir})")
    r = run_cli(cli_args, cwd=pdir, timeout=args.timeout)
    if r.stdout.strip():
        print(r.stdout.strip())
    if r.stderr.strip():
        print(r.stderr.strip(), file=sys.stderr)
    if r.returncode != 0:
        return r.returncode

    if not gfile.is_file() or gfile.stat().st_size == 0:
        raise SystemExit(f"ERROR: Missing or empty graph.json at {gfile}")

    # Deterministic local enrichment: C callbacks, Python nested calls, HTML -> /api/ links
    from graphify_enrich import enrich_graph
    stats = enrich_graph(pdir, gfile)
    if stats["total"] > 0:
        print(f"[enrich] Added {stats['total']} edge(s): c_callbacks={stats['c_callbacks']}, "
              f"py_nested={stats['py_nested']}, html_api={stats['html_api']}")

    # Regenerate GRAPH_REPORT.md when missing, forced, or enriched
    rfile = report_file_for(pdir)
    if not rfile.is_file() or rfile.stat().st_size == 0 or args.force or stats["total"] > 0:
        cr = run_cli(["cluster-only", ".", "--no-label", "--no-viz", "--graph", str(gfile)], cwd=pdir, timeout=args.timeout)
        if cr.returncode != 0 and cr.stderr.strip():
            print(cr.stderr.strip(), file=sys.stderr)

    gdata = json.loads(gfile.read_text(encoding="utf-8", errors="replace"))
    nodes = len(gdata.get("nodes") or [])
    links = len(gdata.get("links") or gdata.get("edges") or [])
    print(f"[verified] graph.json: {gfile} ({gfile.stat().st_size} bytes, nodes={nodes}, edges={links})")
    print(f"[verified] GRAPH_REPORT.md: exists={rfile.is_file()} ({rfile.stat().st_size if rfile.is_file() else 0} bytes)")

    if args.html:
        hr = run_cli(["export", "html", "--graph", str(gfile)], cwd=pdir, timeout=120)
        if hr.returncode != 0:
            print(hr.stderr.strip() or hr.stdout.strip(), file=sys.stderr)
            return hr.returncode
        hfile = pdir / "graphify-out" / "graph.html"
        print(f"[verified] graph.html: exists={hfile.is_file()} ({hfile.stat().st_size if hfile.is_file() else 0} bytes)")

    if args.obsidian:
        if args.obsidian_dir:
            target_dir = Path(args.obsidian_dir).resolve()
        else:
            vault = detect_obsidian_vault()
            if not vault:
                raise SystemExit("ERROR: Obsidian vault not found. Pass --obsidian-dir explicitly.")
            proj_name = safe_slug(args.name or pdir.name)
            target_dir = vault / "Graphify" / proj_name
            # Clean stale auto-generated notes inside isolated Graphify/<proj_name>
            if target_dir.is_dir() and target_dir.parent.name == "Graphify":
                shutil.rmtree(target_dir)
        target_dir.mkdir(parents=True, exist_ok=True)
        obs_r = run_cli(["export", "obsidian", "--graph", str(gfile), "--dir", str(target_dir)], cwd=pdir, timeout=120)
        if obs_r.stdout.strip():
            print(obs_r.stdout.strip())
        if obs_r.returncode != 0:
            print(obs_r.stderr.strip(), file=sys.stderr)
            return obs_r.returncode
        if rfile.is_file():
            shutil.copy2(rfile, target_dir / "00_GRAPH_REPORT.md")
        md_count = len(list(target_dir.rglob("*.md")))
        canvas_count = len(list(target_dir.rglob("*.canvas")))
        print(f"[verified] Obsidian export: {target_dir} (md={md_count}, canvas={canvas_count})")

    return 0


def cmd_overview(args: argparse.Namespace) -> int:
    pdir = Path(args.dir).resolve()
    gfile = graph_file_for(pdir)
    if not gfile.is_file():
        raise SystemExit(f"ERROR: No graph found at {gfile}. Run 'build' first.")
    rfile = report_file_for(pdir)
    if rfile.is_file():
        lines = rfile.read_text(encoding="utf-8", errors="replace").splitlines()
        print("=== GRAPH_REPORT.md (top 40 lines) ===")
        print("\n".join(lines[:40]))
    print("\n=== GOD NODES ===")
    r1 = run_cli(["god-nodes", "--top", str(args.top), "--graph", str(gfile)], cwd=pdir)
    print((r1.stdout or r1.stderr).strip())
    print("\n=== CYCLES ===")
    r2 = run_cli(["cycles", "--graph", str(gfile)], cwd=pdir)
    print((r2.stdout or r2.stderr).strip())
    return 0


def cmd_passthrough(args: argparse.Namespace) -> int:
    pdir = Path(args.dir).resolve()
    gfile = graph_file_for(pdir)
    if not gfile.is_file():
        raise SystemExit(f"ERROR: No graph found at {gfile}. Run 'build' first.")
    if args.cmd == "query":
        cli_args = ["query", args.question, "--depth", str(args.depth), "--budget", str(args.budget), "--graph", str(gfile)]
    elif args.cmd == "explain":
        cli_args = ["explain", args.node, "--graph", str(gfile)]
        if args.all:
            cli_args.append("--all")
    elif args.cmd == "path":
        cli_args = ["path", args.src, args.dst, "--graph", str(gfile)]
    elif args.cmd == "affected":
        cli_args = ["affected", args.node, "--depth", str(args.depth), "--graph", str(gfile)]
    else:
        raise SystemExit(f"ERROR: Unsupported command {args.cmd}")
    r = run_cli(cli_args, cwd=pdir)
    if r.stdout.strip():
        print(r.stdout.strip())
    if r.stderr.strip():
        print(r.stderr.strip(), file=sys.stderr)
    return r.returncode


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Safe Windows/UTF-8 wrapper for graphify")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("doctor", help="Check graphify binary, version, and Obsidian vault")

    pb = sub.add_parser("build", help="Build/update local AST knowledge graph and optionally export HTML/Obsidian")
    pb.add_argument("dir", nargs="?", default=".", help="Project root directory")
    pb.add_argument("--force", action="store_true", help="Force full code-only rebuild")
    pb.add_argument("--html", action="store_true", help="Also emit graphify-out/graph.html")
    pb.add_argument("--obsidian", action="store_true", help="Also export into isolated Obsidian vault subfolder")
    pb.add_argument("--name", default="", help="Project folder name inside <Vault>/Graphify/<name>")
    pb.add_argument("--obsidian-dir", default="", help="Custom Obsidian export directory")
    pb.add_argument("--timeout", type=int, default=300)

    po = sub.add_parser("overview", help="Show GRAPH_REPORT summary, god-nodes, and cycles")
    po.add_argument("dir", nargs="?", default=".")
    po.add_argument("--top", type=int, default=10)

    pq = sub.add_parser("query", help="Query knowledge graph (BFS)")
    pq.add_argument("dir")
    pq.add_argument("question")
    pq.add_argument("--depth", type=int, default=2)
    pq.add_argument("--budget", type=int, default=2000)

    pe = sub.add_parser("explain", help="Explain a node and its neighbors")
    pe.add_argument("dir")
    pe.add_argument("node")
    pe.add_argument("--all", action="store_true")

    pp = sub.add_parser("path", help="Find shortest path between two nodes")
    pp.add_argument("dir")
    pp.add_argument("src")
    pp.add_argument("dst")

    pa = sub.add_parser("affected", help="Find nodes impacted by changing a node")
    pa.add_argument("dir")
    pa.add_argument("node")
    pa.add_argument("--depth", type=int, default=2)
    return p


def main() -> int:
    configure_stdio()
    args = build_parser().parse_args()
    if args.cmd == "doctor":
        return cmd_doctor(args)
    if args.cmd == "build":
        return cmd_build(args)
    if args.cmd == "overview":
        return cmd_overview(args)
    return cmd_passthrough(args)


if __name__ == "__main__":
    raise SystemExit(main())

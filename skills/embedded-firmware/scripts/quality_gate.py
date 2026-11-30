#!/usr/bin/env python3
"""
Quality Gate Planner & Runner for Embedded Firmware (v3.0).
Plans and executes reviewed, workspace-bounded verification commands.
Strictly blocks hardware programming, erase, and destructive operations under Review-first policy.
Part of embedded-firmware v3.0 for Google Antigravity IDE.
"""

import sys
import json
import argparse
import subprocess
from pathlib import Path


DANGEROUS_PATTERNS = [
    "esptool", "st-flash", "jlink", "avrdude", "nrfjprog", "pyocd",
    "erase", "mass_erase", "write_image", "loadfile",
    "git reset --hard", "git clean -fdx", "rm -rf", "format"
]


def check_command_safety(cmd_list: list) -> tuple:
    cmd_str = " ".join(cmd_list).lower()
    for pattern in DANGEROUS_PATTERNS:
        if pattern in cmd_str:
            return False, pattern
    return True, ""


def run_quality_gate(config_path: Path, execute: bool = False, workspace_root: Path = None) -> int:
    config = json.loads(config_path.read_text(encoding="utf-8"))
    steps = config.get("steps", [])
    ws = workspace_root or config_path.parent.resolve()

    print(f"=== Embedded Quality Gate: {config.get('project', 'Unnamed Project')} ===")
    print(f"Mode: {'EXECUTE (Approved Run)' if execute else 'DRY-RUN (Review Plan Only)'}\n")

    overall_exit = 0

    for idx, step in enumerate(steps, 1):
        name = step.get("name", f"Step {idx}")
        cmd = step.get("command", [])
        cwd_rel = step.get("cwd", ".")
        target_dir = (ws / cwd_rel).resolve()

        # 1. Bounds check
        if not target_dir.is_relative_to(ws):
            print(f"[{name}] BLOCKED: Target directory '{target_dir}' escapes workspace.")
            overall_exit = 1
            continue

        # 2. Safety filter
        safe, reason = check_command_safety(cmd)
        if not safe:
            print(f"[{name}] BLOCKED: Prohibited tool/pattern '{reason}' detected.")
            print("  -> Flash/erase/destructive commands require separate explicit user authorization.")
            overall_exit = 1
            continue

        print(f"[{name}] Command: {' '.join(cmd)} (cwd: {cwd_rel})")

        if execute:
            try:
                res = subprocess.run(cmd, cwd=target_dir, capture_output=True, text=True)
                if res.returncode == 0:
                    print(f"  Result: PASS (Exit Code 0)")
                else:
                    print(f"  Result: FAIL (Exit Code {res.returncode})")
                    if res.stderr:
                        print(f"  Error: {res.stderr.strip()[:300]}")
                    overall_exit = 1
            except Exception as e:
                print(f"  Result: FAIL (Execution error: {e})")
                overall_exit = 1
        else:
            print(f"  Result: NOT RUN (Dry-run preview. Run with --execute after review)")

    return overall_exit


def main():
    parser = argparse.ArgumentParser(description="Quality Gate Planner & Runner.")
    parser.add_argument("--config", "-c", required=True, help="Path to quality gate JSON config.")
    parser.add_argument("--execute", action="store_true", help="Execute approved commands. Default is dry-run.")
    parser.add_argument("--workspace", "-w", default=".", help="Workspace root directory.")
    args = parser.parse_args()

    cfg_file = Path(args.config).resolve()
    if not cfg_file.exists():
        print(f"Error: Config '{cfg_file}' not found.", file=sys.stderr)
        sys.exit(1)

    ws_root = Path(args.workspace).resolve()
    sys.exit(run_quality_gate(cfg_file, execute=args.execute, workspace_root=ws_root))


if __name__ == "__main__":
    main()

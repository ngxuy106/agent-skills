#!/usr/bin/env python3
"""
Workspace Scanner for Embedded Firmware Projects (v3.0).
Read-only project inventory scanning MCU, build system, source files, KiCad, and assets.
Part of embedded-firmware v3.0 for Google Antigravity IDE.
"""

import os
import sys
import json
import argparse
from pathlib import Path


EXCLUDE_DIRS = {
    ".git", ".pio", ".vscode", "build", "CMakeFiles", "node_modules",
    "__pycache__", ".idea", "dist", "out"
}


def scan_workspace_tree(root_dir: Path) -> dict:
    inventory = {
        "root": str(root_dir.resolve()),
        "mcu_indicators": [],
        "build_systems": [],
        "hardware_files": {
            "schematics": [],
            "pcbs": [],
            "netlists": [],
            "datasheets": [],
            "photos": []
        },
        "firmware_files": {
            "sources": [],
            "headers": [],
            "linker_scripts": [],
            "startup_files": [],
            "cubemx_ioc": []
        },
        "tests": []
    }

    img_exts = {".png", ".jpg", ".jpeg", ".bmp", ".webp", ".svg"}

    for root, dirs, files in os.walk(root_dir):
        dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
        r_path = Path(root)

        for f in files:
            f_path = r_path / f
            rel = str(f_path.relative_to(root_dir))
            low_f = f.lower()
            suf = f_path.suffix.lower()

            # Build systems
            if f in {"platformio.ini", "CMakeLists.txt", "Makefile"} or suf == ".mk":
                inventory["build_systems"].append(rel)
                # Check platformio or cmake content for MCU
                if f == "platformio.ini":
                    try:
                        content = f_path.read_text(encoding="utf-8", errors="ignore")
                        for line in content.splitlines():
                            if line.strip().startswith("board ="):
                                inventory["mcu_indicators"].append(f"PlatformIO Board: {line.strip()}")
                    except Exception:
                        pass

            # Hardware
            elif suf == ".kicad_sch":
                inventory["hardware_files"]["schematics"].append(rel)
            elif suf == ".kicad_pcb":
                inventory["hardware_files"]["pcbs"].append(rel)
            elif suf == ".xml" and ("netlist" in low_f or "sch" in low_f):
                inventory["hardware_files"]["netlists"].append(rel)
            elif suf == ".pdf":
                inventory["hardware_files"]["datasheets"].append(rel)
            elif suf in img_exts:
                if any(k in rel.lower() for k in ["photo", "pcb", "board", "schematic", "hardware"]):
                    inventory["hardware_files"]["photos"].append(rel)

            # Firmware
            elif suf in {".c", ".cpp", ".cc"}:
                if "test" in low_f or "unity" in low_f:
                    inventory["tests"].append(rel)
                else:
                    inventory["firmware_files"]["sources"].append(rel)
            elif suf in {".h", ".hpp"}:
                inventory["firmware_files"]["headers"].append(rel)
            elif suf == ".ld":
                inventory["firmware_files"]["linker_scripts"].append(rel)
            elif suf == ".s" or suf == ".asm":
                if "startup" in low_f:
                    inventory["firmware_files"]["startup_files"].append(rel)
            elif suf == ".ioc":
                inventory["firmware_files"]["cubemx_ioc"].append(rel)
                inventory["mcu_indicators"].append(f"CubeMX: {f}")

    return inventory


def main():
    parser = argparse.ArgumentParser(description="Scan embedded firmware project workspace (v3.0).")
    parser.add_argument("--root", "-r", default=".", help="Workspace root directory.")
    parser.add_argument("--out-dir", "-o", default=None, help="Output directory to save report.")
    args = parser.parse_args()

    root_path = Path(args.root).resolve()
    if not root_path.exists():
        print(f"Error: Path '{root_path}' does not exist.", file=sys.stderr)
        sys.exit(1)

    result = scan_workspace_tree(root_path)

    out_json = json.dumps(result, indent=2)
    if args.out_dir:
        out_dir = Path(args.out_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "workspace-scan.json").write_text(out_json, encoding="utf-8")
        print(f"[OK] Workspace scan saved to {out_dir / 'workspace-scan.json'}")
    else:
        print(out_json)


if __name__ == "__main__":
    main()

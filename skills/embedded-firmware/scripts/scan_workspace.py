#!/usr/bin/env python3
"""
Workspace Discovery Scanner for Embedded Firmware & Hardware Projects.
Scans the project directory for KiCad files, netlists, datasheets, photos, BOMs, and firmware source.
Part of embedded-firmware-v2.0 Skill for Google Antigravity IDE.
"""

import os
import sys
import json
import argparse
from pathlib import Path

try:
    import yaml
    HAS_YAML = True
except ImportError:
    HAS_YAML = False


def scan_workspace(workspace_dir: Path) -> dict:
    manifest = {
        "workspace_root": str(workspace_dir.resolve()),
        "hardware": {
            "kicad_schematics": [],
            "kicad_pcbs": [],
            "kicad_projects": [],
            "netlists": [],
            "gerbers": []
        },
        "datasheets": [],
        "board_photos": [],
        "boms": [],
        "firmware": {
            "framework_configs": [],
            "cubemx_ioc": [],
            "source_files": [],
            "header_files": []
        },
        "summary": {}
    }

    image_exts = {".png", ".jpg", ".jpeg", ".bmp", ".webp", ".svg"}
    c_source_exts = {".c", ".cpp", ".cc"}
    c_header_exts = {".h", ".hpp"}

    for root, dirs, files in os.walk(workspace_dir):
        # Ignore common build, git, and IDE caches
        dirs[:] = [d for d in dirs if d not in {".git", ".pio", "build", "CMakeFiles", "node_modules", "__pycache__"}]
        root_path = Path(root)

        for f in files:
            file_path = root_path / f
            rel_path = str(file_path.relative_to(workspace_dir))
            suffix = file_path.suffix.lower()

            # Hardware KiCad files
            if suffix == ".kicad_sch":
                manifest["hardware"]["kicad_schematics"].append(rel_path)
            elif suffix == ".kicad_pcb":
                manifest["hardware"]["kicad_pcbs"].append(rel_path)
            elif suffix == ".kicad_pro" or suffix == ".kicad_prl":
                manifest["hardware"]["kicad_projects"].append(rel_path)
            elif suffix == ".xml" and ("netlist" in f.lower() or "schematic" in f.lower()):
                manifest["hardware"]["netlists"].append(rel_path)
            elif suffix in {".gbr", ".ger", ".drl", ".xln"}:
                manifest["hardware"]["gerbers"].append(rel_path)

            # Datasheets
            elif suffix == ".pdf":
                manifest["datasheets"].append(rel_path)

            # Photos & Diagrams
            elif suffix in image_exts:
                if any(k in rel_path.lower() for k in ["photo", "board", "pcb", "hardware", "schematic", "img"]):
                    manifest["board_photos"].append(rel_path)

            # BOM files
            elif suffix in {".csv", ".tsv"} and "bom" in f.lower():
                manifest["boms"].append(rel_path)

            # Firmware configuration & sources
            elif f in {"platformio.ini", "CMakeLists.txt", "Makefile"} or suffix in {".mk"}:
                manifest["firmware"]["framework_configs"].append(rel_path)
            elif suffix == ".ioc":
                manifest["firmware"]["cubemx_ioc"].append(rel_path)
            elif suffix in c_source_exts:
                manifest["firmware"]["source_files"].append(rel_path)
            elif suffix in c_header_exts:
                manifest["firmware"]["header_files"].append(rel_path)

    # Compute Summary
    manifest["summary"] = {
        "schematic_count": len(manifest["hardware"]["kicad_schematics"]),
        "pcb_count": len(manifest["hardware"]["kicad_pcbs"]),
        "datasheet_count": len(manifest["datasheets"]),
        "board_photo_count": len(manifest["board_photos"]),
        "bom_count": len(manifest["boms"]),
        "firmware_sources": len(manifest["firmware"]["source_files"]) + len(manifest["firmware"]["header_files"])
    }

    return manifest


def main():
    parser = argparse.ArgumentParser(description="Scan workspace for embedded hardware and firmware files.")
    parser.add_argument("--workspace", "-w", default=".", help="Workspace root directory to scan.")
    parser.add_argument("--output", "-o", default=None, help="Output file path (JSON or YAML).")
    args = parser.parse_args()

    ws_path = Path(args.workspace).resolve()
    if not ws_path.exists():
        print(f"Error: Workspace path '{ws_path}' does not exist.", file=sys.stderr)
        sys.exit(1)

    manifest = scan_workspace(ws_path)

    # Determine output format
    output_str = ""
    if args.output and args.output.endswith((".yaml", ".yml")) and HAS_YAML:
        output_str = yaml.dump(manifest, sort_keys=False, indent=2)
    else:
        output_str = json.dumps(manifest, indent=2)

    if args.output:
        out_file = Path(args.output)
        out_file.parent.mkdir(parents=True, exist_ok=True)
        out_file.write_text(output_str, encoding="utf-8")
        print(f"[OK] Workspace manifest saved to: {out_file}")
    else:
        print(output_str)


if __name__ == "__main__":
    main()

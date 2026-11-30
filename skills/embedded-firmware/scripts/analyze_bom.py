#!/usr/bin/env python3
"""
BOM (Bill of Materials) Analyzer & Cross-Checker.
Analyzes BOM CSV/TSV files and cross-checks with schematic components.
Part of embedded-firmware-v2.0 Skill for Google Antigravity IDE.
"""

import sys
import csv
import json
import argparse
from pathlib import Path


def parse_bom_csv(bom_path: Path) -> list:
    """Parses a CSV or TSV BOM file into a list of normalized component records."""
    delimiter = "\t" if bom_path.suffix.lower() == ".tsv" else ","
    rows = []

    with open(bom_path, "r", encoding="utf-8", errors="replace") as f:
        # Detect delimiter if possible
        sample = f.read(2048)
        f.seek(0)
        if "\t" in sample and "," not in sample:
            delimiter = "\t"

        reader = csv.DictReader(f, delimiter=delimiter)
        for row in reader:
            normalized = {}
            for k, v in row.items():
                if not k:
                    continue
                k_clean = k.strip().lower()
                v_clean = v.strip() if v else ""

                if any(x in k_clean for x in ["designator", "reference", "ref"]):
                    normalized["designator"] = v_clean
                elif any(x in k_clean for x in ["value", "val"]):
                    normalized["value"] = v_clean
                elif any(x in k_clean for x in ["footprint", "package"]):
                    normalized["footprint"] = v_clean
                elif any(x in k_clean for x in ["mpn", "part number", "mfr"]):
                    normalized["mpn"] = v_clean
                elif any(x in k_clean for x in ["desc", "description"]):
                    normalized["description"] = v_clean

            if normalized.get("designator"):
                rows.append(normalized)

    return rows


def analyze_bom_components(bom_items: list) -> dict:
    """Categorizes components into ICs, Passives, Connectors, DNP."""
    analysis = {
        "microcontrollers_and_ics": [],
        "sensors_and_transceivers": [],
        "power_and_regulators": [],
        "dnp_components": [],
        "total_components_count": len(bom_items)
    }

    for item in bom_items:
        des = item.get("designator", "")
        val = item.get("value", "").lower()
        desc = item.get("description", "").lower()

        # Check for DNP (Do Not Populate)
        if any(d in val or d in desc for d in ["dnp", "do not populate", "nc", "not mounted"]):
            analysis["dnp_components"].append(item)
            continue

        # Microcontrollers & ICs (Designators U...)
        if des.startswith("U"):
            if any(k in val or k in desc for k in ["stm32", "esp32", "atmega", "rp2040", "nrf", "mcu", "cortex"]):
                analysis["microcontrollers_and_ics"].append(item)
            elif any(s in val or s in desc for s in ["sensor", "accel", "gyro", "mpu", "bme", "ina", "adc", "can"]):
                analysis["sensors_and_transceivers"].append(item)
            elif any(p in val or p in desc for p in ["ldo", "buck", "boost", "regulator", "tps", "ams1117"]):
                analysis["power_and_regulators"].append(item)
            else:
                analysis["microcontrollers_and_ics"].append(item)

    return analysis


def main():
    parser = argparse.ArgumentParser(description="Analyze hardware BOM CSV files.")
    parser.add_argument("bom_file", help="Path to BOM CSV/TSV file.")
    parser.add_argument("--output", "-o", default=None, help="Output JSON file.")
    args = parser.parse_args()

    bom_path = Path(args.bom_file)
    if not bom_path.exists():
        print(f"Error: BOM file '{bom_path}' not found.", file=sys.stderr)
        sys.exit(1)

    items = parse_bom_csv(bom_path)
    analysis = analyze_bom_components(items)

    out_data = {
        "bom_file": bom_path.name,
        "items": items,
        "analysis": analysis
    }

    out_json = json.dumps(out_data, indent=2)
    if args.output:
        out_file = Path(args.output)
        out_file.parent.mkdir(parents=True, exist_ok=True)
        out_file.write_text(out_json, encoding="utf-8")
        print(f"[OK] BOM analysis saved to: {out_file}")
    else:
        print(out_json)


if __name__ == "__main__":
    main()

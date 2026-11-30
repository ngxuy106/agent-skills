#!/usr/bin/env python3
"""
KiCad Schematic, Netlist, and PCB Parser.
Extracts component references, values, pin mappings, and net connectivity.
Part of embedded-firmware-v2.0 Skill for Google Antigravity IDE.
"""

import sys
import json
import re
import argparse
import xml.etree.ElementTree as ET
from pathlib import Path

try:
    import yaml
    HAS_YAML = True
except ImportError:
    HAS_YAML = False


def parse_kicad_netlist_xml(xml_path: Path) -> dict:
    """Parses KiCad exported XML netlist file into a structured dictionary."""
    tree = ET.parse(xml_path)
    root = tree.getroot()

    components = {}
    nets = {}

    # 1. Extract Components
    comps_elem = root.find("components")
    if comps_elem is not None:
        for comp in comps_elem.findall("comp"):
            ref = comp.get("ref", "")
            val_elem = comp.find("value")
            fp_elem = comp.find("footprint")
            value = val_elem.text if val_elem is not None and val_elem.text else ""
            footprint = fp_elem.text if fp_elem is not None and fp_elem.text else ""

            components[ref] = {
                "ref": ref,
                "value": value,
                "footprint": footprint,
                "pins": {}
            }

    # 2. Extract Nets and Node Connections
    nets_elem = root.find("nets")
    if nets_elem is not None:
        for net in nets_elem.findall("net"):
            net_name = net.get("name", "")
            net_nodes = []
            for node in net.findall("node"):
                comp_ref = node.get("ref", "")
                pin_num = node.get("pin", "")
                pin_function = node.get("pinfunction", "")
                node_id = f"{comp_ref}:{pin_num}"
                net_nodes.append({
                    "component": comp_ref,
                    "pin": pin_num,
                    "function": pin_function
                })

                if comp_ref in components:
                    components[comp_ref]["pins"][pin_num] = {
                        "net": net_name,
                        "function": pin_function
                    }

            nets[net_name] = net_nodes

    return {"components": components, "nets": nets}


def parse_kicad_sch_sexpr(sch_path: Path) -> dict:
    """Parses .kicad_sch (KiCad v6/v7/v8 S-expression) file to extract symbols and labels."""
    content = sch_path.read_text(encoding="utf-8", errors="replace")

    components = {}
    labels = []

    # Regex to find symbols and their properties
    symbol_blocks = re.findall(r'\(symbol\s+.*?\n\s*\)', content, re.DOTALL)
    for block in symbol_blocks:
        ref_match = re.search(r'\(property\s+"Reference"\s+"([^"]+)"', block)
        val_match = re.search(r'\(property\s+"Value"\s+"([^"]+)"', block)
        fp_match = re.search(r'\(property\s+"Footprint"\s+"([^"]+)"', block)

        if ref_match:
            ref = ref_match.group(1)
            # Skip template power symbols like #PWR
            if ref.startswith("#"):
                continue
            val = val_match.group(1) if val_match else ""
            fp = fp_match.group(1) if fp_match else ""
            components[ref] = {
                "ref": ref,
                "value": val,
                "footprint": fp,
                "pins": {}
            }

    # Extract global and local labels
    for match in re.finditer(r'\((?:global_)?label\s+"([^"]+)"', content):
        labels.append(match.group(1))

    return {
        "schematic_file": sch_path.name,
        "components": components,
        "labels": sorted(list(set(labels))),
        "nets": {}
    }


def categorize_hardware_nets(nets: dict) -> dict:
    """Classifies nets into Power, Ground, Communication, and Control buses."""
    categories = {
        "power_rails": [],
        "ground_rails": [],
        "communication_buses": {},
        "clocks_crystals": [],
        "resets": []
    }

    pwr_keywords = ["vcc", "vdd", "+3v3", "+5v", "+12v", "vbat", "vbus", "3v3", "5v", "vin"]
    gnd_keywords = ["gnd", "vss", "agnd", "dgnd", "ground"]

    for net_name in nets.keys():
        name_lower = net_name.lower()

        if any(p == name_lower or f"_{p}" in name_lower or f"+{p}" in name_lower for p in pwr_keywords):
            categories["power_rails"].append(net_name)
        elif any(g in name_lower for g in gnd_keywords):
            categories["ground_rails"].append(net_name)
        elif any(clk in name_lower for clk in ["osc", "xtal", "clk"]):
            categories["clocks_crystals"].append(net_name)
        elif any(rst in name_lower for rst in ["nrst", "reset", "rst"]):
            categories["resets"].append(net_name)

        # Communication buses
        for bus in ["uart", "usart", "i2c", "spi", "can", "usb", "i2s"]:
            if bus in name_lower:
                if bus not in categories["communication_buses"]:
                    categories["communication_buses"][bus] = []
                categories["communication_buses"][bus].append(net_name)

    return categories


def main():
    parser = argparse.ArgumentParser(description="Parse KiCad Netlists and Schematics.")
    parser.add_argument("input_file", help="Path to .kicad_sch or netlist .xml file.")
    parser.add_argument("--output", "-o", default=None, help="Output JSON/YAML file.")
    args = parser.parse_args()

    in_path = Path(args.input_file)
    if not in_path.exists():
        print(f"Error: Input file '{in_path}' not found.", file=sys.stderr)
        sys.exit(1)

    suffix = in_path.suffix.lower()
    if suffix == ".xml":
        data = parse_kicad_netlist_xml(in_path)
    elif suffix == ".kicad_sch":
        data = parse_kicad_sch_sexpr(in_path)
    else:
        print(f"Error: Unsupported file format '{suffix}'. Supported: .xml, .kicad_sch", file=sys.stderr)
        sys.exit(1)

    if data.get("nets"):
        data["classified_nets"] = categorize_hardware_nets(data["nets"])

    if args.output and args.output.endswith((".yaml", ".yml")) and HAS_YAML:
        out_text = yaml.dump(data, sort_keys=False, indent=2)
    else:
        out_text = json.dumps(data, indent=2)

    if args.output:
        out_file = Path(args.output)
        out_file.parent.mkdir(parents=True, exist_ok=True)
        out_file.write_text(out_text, encoding="utf-8")
        print(f"[OK] Parsed hardware data saved to: {out_file}")
    else:
        print(out_text)


if __name__ == "__main__":
    main()

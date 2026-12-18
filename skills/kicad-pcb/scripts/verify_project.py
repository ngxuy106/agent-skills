"""Headless KiCad evidence gate. No project files are modified."""
import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

BLOCKING_TYPES = frozenset({
    "clearance", "shorting_items", "unconnected_items", "tracks_crossing",
    "hole_clearance", "hole_to_hole", "copper_edge_clearance", "copper_sliver",
    "annular_width", "drill_out_of_range", "track_width", "via_diameter",
    "via_hole_larger_than_pad", "microvia_drill_out_of_range",
    "solder_mask_bridge", "courtyards_overlap", "missing_footprint",
    "extra_footprint", "duplicate_footprints", "net_conflict",
    "pin_not_connected", "pin_not_driven", "power_pin_not_driven",
    "multiple_net_names", "lib_symbol_mismatch", "malformed_courtyard",
    "invalid_outline", "starved_thermal",
})
COSMETIC_TYPES = frozenset({
    "silk_over_copper", "silk_overlap", "silk_edge_clearance",
    "text_height", "text_thickness", "nonmirrored_text_on_back_layer",
})
TRIAGE_KEYS = ("blocking", "review", "cosmetic", "excluded")


def classify_violation(violation):
    sev = violation.get("severity", "unknown")
    vtype = violation.get("type", "unknown")
    if sev == "exclusion":
        return "excluded"
    if vtype in BLOCKING_TYPES or sev == "error":
        return "blocking"
    if vtype in COSMETIC_TYPES:
        return "cosmetic"
    return "review"


def _is_ignored_entry(path):
    return path.name.startswith(".") or path.name.startswith("_restore_backup_")


def _pick_by_pro(items, pros, kind):
    if len(pros) == 1:
        pro_stem = pros[0].stem
        matched = [item for item in items if (item[0].stem if isinstance(item, tuple) else item.stem) == pro_stem]
        if len(matched) == 1:
            return matched[0]
    names = ", ".join(item[0].name if isinstance(item, tuple) else item.name for item in items)
    raise ValueError(f"multiple {kind} found ({names}); pass --sch/--pcb explicitly")


def discover_targets(project, sch_arg=None, pcb_arg=None):
    if sch_arg is not None or pcb_arg is not None:
        sch = (sch_arg if sch_arg.is_absolute() else project / sch_arg).resolve() if sch_arg else None
        pcb = (pcb_arg if pcb_arg.is_absolute() else project / pcb_arg).resolve() if pcb_arg else None
        if sch is not None and not sch.is_file():
            raise ValueError(f"schematic file not found: {sch}")
        if pcb is not None and not pcb.is_file():
            raise ValueError(f"PCB file not found: {pcb}")
        mode = "full" if sch and pcb else "pcb_only" if pcb else "sch_only"
        return mode, sch, pcb

    schs = sorted(p for p in project.glob("*.kicad_sch") if p.is_file() and not _is_ignored_entry(p))
    pcbs = sorted(p for p in project.glob("*.kicad_pcb") if p.is_file() and not _is_ignored_entry(p))
    pros = sorted(p for p in project.glob("*.kicad_pro") if p.is_file() and not _is_ignored_entry(p))
    pcb_by_stem = {p.stem: p for p in pcbs}
    pairs = [(s, pcb_by_stem[s.stem]) for s in schs if s.stem in pcb_by_stem]

    if len(pairs) == 1:
        return "full", pairs[0][0], pairs[0][1]
    if len(pairs) > 1:
        sch, pcb = _pick_by_pro(pairs, pros, "matching schematic/PCB pairs")
        return "full", sch, pcb
    if pcbs and not schs:
        pcb = pcbs[0] if len(pcbs) == 1 else _pick_by_pro(pcbs, pros, "PCB files")
        return "pcb_only", None, pcb
    if schs and not pcbs:
        sch = schs[0] if len(schs) == 1 else _pick_by_pro(schs, pros, "schematic files")
        return "sch_only", sch, None
    if schs and pcbs:
        raise ValueError(
            f"mismatched schematic/PCB stems ({[s.name for s in schs]} vs {[p.name for p in pcbs]}); "
            "pass --sch and --pcb explicitly"
        )
    raise ValueError("no .kicad_sch or .kicad_pcb found in project directory")


def find_cli(explicit):
    if explicit:
        path = Path(explicit)
        if path.is_file():
            return path
        raise FileNotFoundError(path)
    found = shutil.which("kicad-cli") or shutil.which("kicad-cli.exe")
    if found:
        return Path(found)
    root = Path(r"C:\Program Files\KiCad")
    matches = sorted(root.glob("*/bin/kicad-cli.exe"), reverse=True)
    if matches:
        return matches[0]
    mac = Path("/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli")
    if mac.is_file():
        return mac
    # Flatpak normally exposes KiCad through `flatpak run`, not a direct executable.
    # Callers can provide a wrapper executable with --cli.
    raise FileNotFoundError("kicad-cli not found")


def run(cli, args, timeout):
    try:
        proc = subprocess.run([str(cli), *map(str, args)], capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=timeout)
    except subprocess.TimeoutExpired as exc:
        return {"command": [str(cli), *map(str, args)], "exit_code": None,
                "error": f"timeout after {exc.timeout} seconds"}
    return {"command": [str(cli), *map(str, args)], "exit_code": proc.returncode,
            "stdout": proc.stdout[-4000:], "stderr": proc.stderr[-4000:]}


def report_step(cli, args, path, timeout, require_parity=True):
    result = run(cli, args, timeout)
    result["report"] = str(path)
    result["report_exists"] = path.is_file()
    if path.is_file():
        result["report_bytes"] = path.stat().st_size
        try:
            report = json.loads(path.read_text(encoding="utf-8", errors="replace"))
            if not isinstance(report, dict):
                raise ValueError("report JSON must be an object")
            groups = {key: value for key, value in report.items()
                      if key in ("violations", "unconnected_items", "schematic_parity") and isinstance(value, list)}
            if isinstance(report.get("sheets"), list):
                groups["violations"] = [item for sheet in report["sheets"] if isinstance(sheet, dict)
                                        for item in sheet.get("violations", [])]
            required_keys = ("violations", "unconnected_items", "schematic_parity") if require_parity else ("violations", "unconnected_items")
            result["schema_valid"] = (isinstance(report.get("sheets"), list) if path.stem == "erc"
                                      else all(isinstance(report.get(key), list) for key in required_keys))
            violations = [v for group in groups.values() for v in group if isinstance(v, dict)]
            result["counts_by_group"] = {key: len(value) for key, value in groups.items()}
            result["counts_by_severity"] = dict(Counter(v.get("severity", "unknown") for v in violations))
            result["counts_by_type"] = dict(Counter(v.get("type", "unknown") for v in violations))
            result["counts_by_triage"] = dict(Counter(classify_violation(v) for v in violations))
            result["ignored_checks"] = report.get("ignored_checks", [])
            result["sample_violations"] = violations[:30]
            result["total_items"] = len(violations)
        except (ValueError, UnicodeError) as exc:
            result["report_error"] = str(exc)
    code = result["exit_code"]
    report_valid = result["report_exists"] and result.get("schema_valid", False) and "report_error" not in result
    active = sum(count for severity, count in result.get("counts_by_severity", {}).items() if severity != "exclusion")
    result["active_violations"] = active
    inconsistent = code == 5 and result.get("total_items", 0) == 0
    result["outcome"] = ("command_failure" if code not in (0, 5) or not report_valid or inconsistent else
                         "violations" if active else "passed")
    if inconsistent:
        result["report_error"] = "exit code 5 but JSON contains no violations or exclusions"
    result["passed"] = result["outcome"] == "passed"
    return result


def compute_baseline_diff(baseline_path, current_steps):
    if not baseline_path.is_file():
        raise ValueError(f"baseline evidence file not found: {baseline_path}")
    prev_data = json.loads(baseline_path.read_text(encoding="utf-8", errors="replace"))
    prev_steps = prev_data.get("steps")
    if not isinstance(prev_steps, dict):
        raise ValueError("baseline evidence JSON missing 'steps' object")
    step_diffs = {}
    net_delta = 0
    for name in ("erc", "drc"):
        curr = current_steps.get(name, {})
        prev = prev_steps.get(name, {})
        if "counts_by_type" not in curr:
            continue
        curr_types = curr.get("counts_by_type", {})
        prev_types = prev.get("counts_by_type", {})
        resolved = {k: prev_types[k] - curr_types.get(k, 0) for k in prev_types if prev_types[k] > curr_types.get(k, 0)}
        new = {k: curr_types[k] - prev_types.get(k, 0) for k in curr_types if curr_types[k] > prev_types.get(k, 0)}
        unchanged = sorted(k for k in curr_types if curr_types[k] > 0 and curr_types[k] == prev_types.get(k, 0))
        delta_active = curr.get("active_violations", 0) - prev.get("active_violations", 0)
        net_delta += delta_active
        step_diffs[name] = {
            "resolved": resolved, "new": new,
            "unchanged_types": unchanged, "delta_active": delta_active,
        }
    return {"baseline": str(baseline_path), "steps": step_diffs, "net_active_delta": net_delta}


def _build_triage_summary(steps):
    summary = {key: 0 for key in TRIAGE_KEYS}
    for name in ("erc", "drc"):
        triage = steps.get(name, {}).get("counts_by_triage", {})
        for key in TRIAGE_KEYS:
            summary[key] += triage.get(key, 0)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path, help="directory containing KiCad project files")
    parser.add_argument("--sch", type=Path, help="explicit .kicad_sch file (relative to project or absolute)")
    parser.add_argument("--pcb", type=Path, help="explicit .kicad_pcb file (relative to project or absolute)")
    parser.add_argument("--baseline", type=Path, help="previous evidence.json to diff against")
    parser.add_argument("--cli", help="path to kicad-cli")
    parser.add_argument("--output", type=Path, help="new evidence directory; must not exist")
    parser.add_argument("--export", action="store_true", help="export Gerber and drill only after checks pass")
    parser.add_argument("--layers", help="comma-separated Gerber layers; required with --export")
    parser.add_argument("--timeout", type=int, default=300, help="seconds per KiCad command (default: 300)")
    args = parser.parse_args()
    project = args.project.resolve()
    if not project.is_dir():
        parser.error("project directory does not exist")
    try:
        mode, sch, pcb = discover_targets(project, args.sch, args.pcb)
    except ValueError as exc:
        parser.error(str(exc))
    if args.export and mode == "sch_only":
        parser.error("--export requires a PCB file")
    if args.export and not args.layers:
        parser.error("--export requires --layers selected for this board")
    if args.timeout <= 0:
        parser.error("--timeout must be positive")
    baseline_path = args.baseline.resolve() if args.baseline else None
    if baseline_path and not baseline_path.is_file():
        parser.error(f"baseline evidence file not found: {baseline_path}")
    output = args.output.resolve() if args.output else Path(tempfile.mkdtemp(prefix="kicad-evidence-"))
    if args.output and output.exists():
        parser.error(f"output directory already exists: {output}")
    if args.output:
        output.mkdir(parents=True)
    evidence = {
        "project": str(project), "mode": mode,
        "schematic": str(sch) if sch else None, "pcb": str(pcb) if pcb else None,
        "parity_verified": False, "output": str(output), "status": "unverified", "steps": {},
    }
    try:
        cli = find_cli(args.cli)
        evidence["steps"]["version"] = run(cli, ["version"], args.timeout)
        executed = []
        if sch:
            erc = output / "erc.json"
            evidence["steps"]["erc"] = report_step(
                cli, ["sch", "erc", "--format", "json", "--severity-all", "--exit-code-violations", "--output", erc, sch],
                erc, args.timeout)
            executed.append("erc")
        else:
            evidence["steps"]["erc"] = {"outcome": "skipped", "reason": "no_schematic"}
        if pcb:
            drc = output / "drc.json"
            drc_args = ["pcb", "drc", "--format", "json", "--severity-all"]
            if mode == "full":
                drc_args.append("--schematic-parity")
            drc_args.extend(["--refill-zones", "--exit-code-violations", "--output", drc, pcb])
            evidence["steps"]["drc"] = report_step(cli, drc_args, drc, args.timeout, require_parity=(mode == "full"))
            if mode == "full" and evidence["steps"]["drc"].get("schema_valid"):
                evidence["parity_verified"] = True
            executed.append("drc")
        else:
            evidence["steps"]["drc"] = {"outcome": "skipped", "reason": "no_pcb"}

        evidence["triage_summary"] = _build_triage_summary(evidence["steps"])
        checks_pass = all(evidence["steps"][key]["passed"] for key in executed)
        outcomes = [evidence["steps"][key]["outcome"] for key in executed]
        pass_status = {"full": "erc_drc_passed", "pcb_only": "drc_only_passed", "sch_only": "erc_only_passed"}[mode]
        evidence["status"] = (pass_status if checks_pass else
                              "command_failure" if "command_failure" in outcomes else "violations")
        if baseline_path:
            evidence["baseline_diff"] = compute_baseline_diff(baseline_path, evidence["steps"])
        if args.export and checks_pass and pcb is not None:
            gerber_dir = output / "gerbers"
            gerber_dir.mkdir()
            evidence["steps"]["gerbers"] = run(cli, ["pcb", "export", "gerbers", "--layers", args.layers, "--output", gerber_dir, pcb], args.timeout)
            evidence["steps"]["drill"] = run(cli, ["pcb", "export", "drill", "--output", gerber_dir, pcb], args.timeout)
            files = [p.name for p in gerber_dir.iterdir() if p.is_file() and p.stat().st_size > 0]
            evidence["export_files"] = files
            def valid_gerber(path):
                head = path.read_bytes()[:4096]
                return b"%FS" in head and (b"G04" in head or b"%TF" in head)
            def layer_found(layer):
                suffixes = {"F.Cu": (".gtl",), "B.Cu": (".gbl",), "Edge.Cuts": (".gko", ".gm1"),
                          "F.Mask": ".gts", "B.Mask": ".gbs", "F.Paste": ".gtp",
                          "B.Paste": ".gbp", "F.Silkscreen": ".gto", "B.Silkscreen": ".gbo"}.get(layer)
                inner = re.fullmatch(r"In(\d+)\.Cu", layer)
                if inner:
                    suffixes = (f".g{inner.group(1)}",)
                if isinstance(suffixes, str):
                    suffixes = (suffixes,)
                return any(valid_gerber(p) for p in gerber_dir.iterdir() if p.is_file() and
                           ((suffixes is not None and p.name.lower().endswith(suffixes)) or
                            ("-" + layer.lower().replace(".", "_") + ".") in p.name.lower()))
            requested = [layer.strip() for layer in args.layers.split(",") if layer.strip()]
            evidence["layers_found"] = {layer: layer_found(layer) for layer in requested}
            drills = [p for p in gerber_dir.iterdir() if p.suffix.lower() == ".drl" and p.is_file()]
            has_drill = any(b"M48" in p.read_bytes()[:1024] for p in drills)
            export_ok = all(evidence["steps"][key]["exit_code"] == 0 for key in ("gerbers", "drill")) and all(evidence["layers_found"].values()) and has_drill
            evidence["status"] = "exports_present_unreviewed" if export_ok else "export_incomplete"
    except (OSError, ValueError) as exc:
        evidence["error"] = str(exc)
    finally:
        (output / "evidence.json").write_text(json.dumps(evidence, ensure_ascii=False, indent=2), encoding="utf-8")
        summary_out = {
            "status": evidence["status"],
            "mode": evidence["mode"],
            "triage_summary": evidence.get("triage_summary"),
            "evidence": str(output / "evidence.json"),
        }
        if "baseline_diff" in evidence:
            summary_out["net_active_delta"] = evidence["baseline_diff"]["net_active_delta"]
        print(json.dumps(summary_out, ensure_ascii=False))
    return 0 if evidence["status"] in ("erc_drc_passed", "drc_only_passed", "erc_only_passed", "exports_present_unreviewed") else 1


if __name__ == "__main__":
    sys.exit(main())

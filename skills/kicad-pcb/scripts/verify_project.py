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


def report_step(cli, args, path, timeout):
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
            result["schema_valid"] = (isinstance(report.get("sheets"), list) if path.stem == "erc"
                                      else all(isinstance(report.get(key), list) for key in
                                               ("violations", "unconnected_items", "schematic_parity")))
            violations = [v for group in groups.values() for v in group if isinstance(v, dict)]
            result["counts_by_group"] = {key: len(value) for key, value in groups.items()}
            result["counts_by_severity"] = dict(Counter(v.get("severity", "unknown") for v in violations))
            result["counts_by_type"] = dict(Counter(v.get("type", "unknown") for v in violations))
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path, help="directory containing matching .kicad_sch and .kicad_pcb")
    parser.add_argument("--cli", help="path to kicad-cli")
    parser.add_argument("--output", type=Path, help="new evidence directory; must not exist")
    parser.add_argument("--export", action="store_true", help="export Gerber and drill only after ERC and DRC pass")
    parser.add_argument("--layers", help="comma-separated Gerber layers; required with --export")
    parser.add_argument("--timeout", type=int, default=300, help="seconds per KiCad command (default: 300)")
    args = parser.parse_args()
    project = args.project.resolve()
    if not project.is_dir():
        parser.error("project directory does not exist")
    pairs = [(sch, sch.with_suffix(".kicad_pcb")) for sch in project.glob("*.kicad_sch")]
    pairs = [(sch, pcb) for sch, pcb in pairs if pcb.is_file()]
    if len(pairs) != 1:
        parser.error(f"expected exactly one matching schematic/PCB pair; found {len(pairs)}")
    if args.export and not args.layers:
        parser.error("--export requires --layers selected for this board")
    if args.timeout <= 0:
        parser.error("--timeout must be positive")
    sch, pcb = pairs[0]
    output = args.output.resolve() if args.output else Path(tempfile.mkdtemp(prefix="kicad-evidence-"))
    if args.output and output.exists():
        parser.error(f"output directory already exists: {output}")
    if args.output:
        output.mkdir(parents=True)
    evidence = {"project": str(project), "schematic": str(sch), "pcb": str(pcb),
                "output": str(output), "status": "unverified", "steps": {}}
    try:
        cli = find_cli(args.cli)
        evidence["steps"]["version"] = run(cli, ["version"], args.timeout)
        erc = output / "erc.json"
        drc = output / "drc.json"
        evidence["steps"]["erc"] = report_step(cli, ["sch", "erc", "--format", "json", "--severity-all", "--exit-code-violations", "--output", erc, sch], erc, args.timeout)
        evidence["steps"]["drc"] = report_step(cli, ["pcb", "drc", "--format", "json", "--severity-all", "--schematic-parity", "--refill-zones", "--exit-code-violations", "--output", drc, pcb], drc, args.timeout)
        checks_pass = all(evidence["steps"][key]["passed"] for key in ("erc", "drc"))
        outcomes = [evidence["steps"][key]["outcome"] for key in ("erc", "drc")]
        evidence["status"] = "erc_drc_passed" if checks_pass else "violations" if "violations" in outcomes else "command_failure"
        if args.export and checks_pass:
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
        print(json.dumps({"status": evidence["status"], "evidence": str(output / "evidence.json")}, ensure_ascii=False))
    return 0 if evidence["status"] in ("erc_drc_passed", "exports_present_unreviewed") else 1


if __name__ == "__main__":
    sys.exit(main())

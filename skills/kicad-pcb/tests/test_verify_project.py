import importlib.util
import json
import re
import subprocess
import sys
import tempfile
import unittest
import uuid
from pathlib import Path
from unittest.mock import patch

SKILL_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = SKILL_ROOT / "scripts" / "verify_project.py"
spec = importlib.util.spec_from_file_location("verify_project", SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

try:
    KICAD_CLI = module.find_cli(None)
except FileNotFoundError:
    KICAD_CLI = None


def _write_minimal_sch(path):
    path.write_text(
        f'(kicad_sch (version 20250114) (generator "eeschema") (uuid "{uuid.uuid4()}") '
        '(paper "A4") (lib_symbols) (embedded_fonts no))\n',
        encoding="utf-8",
    )


def _write_minimal_pcb(path):
    lines = [
        '(kicad_pcb (version 20241229) (generator "pcbnew") (generator_version "9.0")',
        '  (general (thickness 1.6))',
        '  (paper "A4")',
        '  (layers (0 "F.Cu" signal) (31 "B.Cu" signal) (44 "Edge.Cuts" user))',
        '  (setup (pad_to_mask_clearance 0))',
        '  (net 0 "")',
    ]
    for (x1, y1), (x2, y2) in [((0, 0), (30, 0)), ((30, 0), (30, 20)), ((30, 20), (0, 20)), ((0, 20), (0, 0))]:
        lines.append(
            f'  (gr_line (start {x1} {y1}) (end {x2} {y2}) '
            f'(stroke (width 0.1) (type default)) (layer "Edge.Cuts") (uuid "{uuid.uuid4()}"))'
        )
    lines.append(")")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


class ReportGateTests(unittest.TestCase):
    def check_report(self, code, violations, payload=None, require_parity=True):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / ("erc.json" if payload is None else "drc.json")
            if payload is None and path.stem == "erc":
                data = {"sheets": [{"violations": violations}], "ignored_checks": []}
            else:
                data = payload
            path.write_text(json.dumps(data), encoding="utf-8")
            with patch.object(module, "run", return_value={"exit_code": code, "command": []}):
                return module.report_step("cli", [], path, 5, require_parity=require_parity)

    def test_zero_exit_with_warning_is_not_pass(self):
        result = self.check_report(0, [{"severity": "warning", "type": "pin_to_pin"}])
        self.assertEqual(result["outcome"], "violations")
        self.assertFalse(result["passed"])

    def test_exclusion_only_may_pass_even_with_code_five(self):
        result = self.check_report(5, [{"severity": "exclusion", "type": "pin_to_pin"}])
        self.assertEqual(result["outcome"], "passed")
        self.assertTrue(result["passed"])

    def test_sample_is_bounded(self):
        result = self.check_report(5, [{"severity": "error", "type": "x"}] * 100)
        self.assertEqual(result["total_items"], 100)
        self.assertEqual(len(result["sample_violations"]), 30)

    def test_exit_five_with_empty_report_is_failure(self):
        result = self.check_report(5, [])
        self.assertEqual(result["outcome"], "command_failure")
        self.assertFalse(result["passed"])

    def test_json_list_is_failure(self):
        result = self.check_report(0, [], payload=[])
        self.assertEqual(result["outcome"], "command_failure")
        self.assertIn("report_error", result)

    def test_missing_parity_key_is_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "drc.json"
            path.write_text(json.dumps({"violations": [], "unconnected_items": []}), encoding="utf-8")
            with patch.object(module, "run", return_value={"exit_code": 0, "command": []}):
                result = module.report_step("cli", [], path, 5)
        self.assertEqual(result["outcome"], "command_failure")


class TriageTests(unittest.TestCase):
    def test_triage_classification(self):
        self.assertEqual(module.classify_violation({"severity": "error", "type": "solder_mask_bridge"}), "blocking")
        self.assertEqual(module.classify_violation({"severity": "warning", "type": "hole_to_hole"}), "blocking")
        self.assertEqual(module.classify_violation({"severity": "error", "type": "custom_unknown"}), "blocking")
        self.assertEqual(module.classify_violation({"severity": "warning", "type": "track_dangling"}), "review")
        self.assertEqual(module.classify_violation({"severity": "warning", "type": "lib_footprint_mismatch"}), "review")
        self.assertEqual(module.classify_violation({"severity": "warning", "type": "unconnected_wire_endpoint"}), "review")
        self.assertEqual(module.classify_violation({"severity": "warning", "type": "silk_over_copper"}), "cosmetic")
        self.assertEqual(module.classify_violation({"severity": "warning", "type": "text_height"}), "cosmetic")
        self.assertEqual(module.classify_violation({"severity": "warning", "type": "nonmirrored_text_on_back_layer"}), "cosmetic")
        # An error severity is never downgraded to cosmetic
        self.assertEqual(module.classify_violation({"severity": "error", "type": "silk_over_copper"}), "blocking")
        self.assertEqual(module.classify_violation({"severity": "exclusion", "type": "clearance"}), "excluded")


class DiscoveryAndBaselineTests(unittest.TestCase):
    def test_pcb_only_discovery_ignores_restore_backup(self):
        with tempfile.TemporaryDirectory() as directory:
            proj = Path(directory)
            (proj / "_restore_backup_2026-01-01").mkdir()
            (proj / "board.kicad_pcb").write_text("", encoding="utf-8")
            (proj / "board.kicad_pro").write_text("{}", encoding="utf-8")
            mode, sch, pcb = module.discover_targets(proj)
        self.assertEqual(mode, "pcb_only")
        self.assertIsNone(sch)
        self.assertEqual(pcb.name, "board.kicad_pcb")

    def test_mismatched_stems_require_explicit_flags(self):
        with tempfile.TemporaryDirectory() as directory:
            proj = Path(directory)
            (proj / "a.kicad_sch").write_text("", encoding="utf-8")
            (proj / "b.kicad_pcb").write_text("", encoding="utf-8")
            with self.assertRaises(ValueError):
                module.discover_targets(proj)
            mode, sch, pcb = module.discover_targets(proj, Path("a.kicad_sch"), Path("b.kicad_pcb"))
        self.assertEqual((mode, sch.name, pcb.name), ("full", "a.kicad_sch", "b.kicad_pcb"))

    def test_multi_pair_uses_single_kicad_pro(self):
        with tempfile.TemporaryDirectory() as directory:
            proj = Path(directory)
            for name in ("main", "alt"):
                (proj / f"{name}.kicad_sch").write_text("", encoding="utf-8")
                (proj / f"{name}.kicad_pcb").write_text("", encoding="utf-8")
            (proj / "main.kicad_pro").write_text("{}", encoding="utf-8")
            mode, sch, pcb = module.discover_targets(proj)
        self.assertEqual((mode, sch.name, pcb.name), ("full", "main.kicad_sch", "main.kicad_pcb"))

    def test_pcb_only_drc_without_parity_key_is_valid(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "drc.json"
            path.write_text(json.dumps({"violations": [], "unconnected_items": []}), encoding="utf-8")
            with patch.object(module, "run", return_value={"exit_code": 0, "command": []}):
                result = module.report_step("cli", [], path, 5, require_parity=False)
        self.assertTrue(result["passed"])
        self.assertEqual(result["outcome"], "passed")

    def test_baseline_diff(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory) / "prev.json"
            base.write_text(json.dumps({
                "steps": {
                    "drc": {"counts_by_type": {"clearance": 5, "silk_overlap": 2}, "active_violations": 7},
                }
            }), encoding="utf-8")
            diff = module.compute_baseline_diff(base, {
                "drc": {"counts_by_type": {"clearance": 2, "silk_overlap": 2, "track_dangling": 1}, "active_violations": 5},
            })
        self.assertEqual(diff["net_active_delta"], -2)
        self.assertEqual(diff["steps"]["drc"]["resolved"], {"clearance": 3})
        self.assertEqual(diff["steps"]["drc"]["new"], {"track_dangling": 1})
        self.assertEqual(diff["steps"]["drc"]["unchanged_types"], ["silk_overlap"])


class SkillIntegrityTests(unittest.TestCase):
    def test_skill_md_line_limit(self):
        lines = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8").splitlines()
        self.assertLessEqual(len(lines), 60)

    def test_all_local_markdown_links_resolve(self):
        md_files = [SKILL_ROOT / "SKILL.md", *(SKILL_ROOT / "references").glob("*.md")]
        link_re = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
        for md in md_files:
            text = md.read_text(encoding="utf-8")
            for target in link_re.findall(text):
                if target.startswith(("http://", "https://", "#")):
                    continue
                rel = target.split("#", 1)[0]
                resolved = (md.parent / rel).resolve()
                self.assertTrue(resolved.exists(), f"Broken link in {md.name}: {target}")


@unittest.skipUnless(KICAD_CLI is not None, "kicad-cli not installed")
class KiCadCliSmokeTests(unittest.TestCase):
    def test_full_and_pcb_only_smoke(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            full_dir = root / "full"
            full_dir.mkdir()
            _write_minimal_sch(full_dir / "smoke.kicad_sch")
            _write_minimal_pcb(full_dir / "smoke.kicad_pcb")
            out_full = root / "out_full"
            proc_full = subprocess.run(
                [sys.executable, str(SCRIPT), str(full_dir), "--cli", str(KICAD_CLI), "--output", str(out_full)],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(proc_full.returncode, 0, proc_full.stdout + proc_full.stderr)
            ev_full = json.loads((out_full / "evidence.json").read_text(encoding="utf-8"))
            self.assertEqual(ev_full["status"], "erc_drc_passed")
            self.assertTrue(ev_full["parity_verified"])

            pcb_dir = root / "pcb_only"
            pcb_dir.mkdir()
            _write_minimal_pcb(pcb_dir / "smoke.kicad_pcb")
            out_pcb = root / "out_pcb"
            proc_pcb = subprocess.run(
                [sys.executable, str(SCRIPT), str(pcb_dir), "--cli", str(KICAD_CLI), "--output", str(out_pcb)],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(proc_pcb.returncode, 0, proc_pcb.stdout + proc_pcb.stderr)
            ev_pcb = json.loads((out_pcb / "evidence.json").read_text(encoding="utf-8"))
            self.assertEqual(ev_pcb["status"], "drc_only_passed")
            self.assertFalse(ev_pcb["parity_verified"])
            self.assertEqual(ev_pcb["steps"]["erc"]["outcome"], "skipped")


if __name__ == "__main__":
    unittest.main()

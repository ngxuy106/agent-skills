import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "verify_project.py"
spec = importlib.util.spec_from_file_location("verify_project", SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class ReportGateTests(unittest.TestCase):
    def check_report(self, code, violations, payload=None):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "erc.json"
            path.write_text(json.dumps(payload if payload is not None else
                                       {"sheets": [{"violations": violations}], "ignored_checks": []}), encoding="utf-8")
            with patch.object(module, "run", return_value={"exit_code": code, "command": []}):
                return module.report_step("cli", [], path, 5)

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


if __name__ == "__main__":
    unittest.main()

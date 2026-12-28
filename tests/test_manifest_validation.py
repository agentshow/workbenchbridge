import copy
import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from workbenchbridge.cli import main
from workbenchbridge.manifest import Manifest, ManifestError, validate_manifest_data

from helpers import PROJECT_ROOT


class ManifestValidationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sample = json.loads(
            (PROJECT_ROOT / "config" / "manifest.json").read_text(encoding="utf-8")
        )

    def test_sample_manifest_has_no_errors(self):
        errors, warnings = validate_manifest_data(self.sample)
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])

    def test_load_uses_same_validation(self):
        manifest = Manifest(copy.deepcopy(self.sample), Path("manifest.json"))
        self.assertEqual(list(manifest.metrics), ["net_revenue"])

    def test_missing_metrics_is_an_error(self):
        data = copy.deepcopy(self.sample)
        del data["metrics"]
        with self.assertRaises(ManifestError):
            Manifest(data, Path("manifest.json"))

    def test_non_object_root_is_rejected(self):
        with self.assertRaises(ManifestError):
            Manifest(["not", "an", "object"], Path("manifest.json"))

    def test_sql_without_region_marker_is_an_error(self):
        data = copy.deepcopy(self.sample)
        data["metrics"]["net_revenue"]["sql"] = data["metrics"]["net_revenue"]["sql"].replace(
            "/*REGION_FILTER*/", ""
        )
        errors, _ = validate_manifest_data(data)
        self.assertTrue(any("REGION_FILTER" in error for error in errors))

    def test_period_bounds_are_validated(self):
        data = copy.deepcopy(self.sample)
        data["metrics"]["net_revenue"]["periods"]["2026Q4"]["end"] = "2026-09-30"
        errors, _ = validate_manifest_data(data)
        self.assertTrue(any("start before end" in error for error in errors))

    def test_unknown_default_period_is_an_error(self):
        data = copy.deepcopy(self.sample)
        data["metrics"]["net_revenue"]["default_period"] = "missing"
        errors, _ = validate_manifest_data(data)
        self.assertTrue(any("default_period" in error for error in errors))

    def test_entity_required_fields_are_validated(self):
        data = copy.deepcopy(self.sample)
        del data["entities"]["customer"]["id_column"]
        errors, _ = validate_manifest_data(data)
        self.assertTrue(any("Entity 'customer'" in error and "id_column" in error for error in errors))

    def test_cli_returns_zero_for_valid_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "manifest.json"
            target.write_text(json.dumps(self.sample), encoding="utf-8")
            output = io.StringIO()
            with redirect_stdout(output):
                code = main(["validate-manifest", "--path", str(target)])
            result = json.loads(output.getvalue())
        self.assertEqual(code, 0)
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["metrics"], 1)

    def test_cli_returns_one_for_invalid_manifest(self):
        data = copy.deepcopy(self.sample)
        data["metrics"]["net_revenue"]["sql"] = "SELECT 1"
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "manifest.json"
            target.write_text(json.dumps(data), encoding="utf-8")
            output = io.StringIO()
            with redirect_stdout(output):
                code = main(["validate-manifest", "--path", str(target)])
            result = json.loads(output.getvalue())
        self.assertEqual(code, 1)
        self.assertEqual(result["status"], "invalid")
        self.assertTrue(result["errors"])

    def test_cli_returns_two_for_bad_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "manifest.json"
            target.write_text("{not-json", encoding="utf-8")
            output = io.StringIO()
            with redirect_stdout(output):
                code = main(["validate-manifest", "--path", str(target)])
            result = json.loads(output.getvalue())
        self.assertEqual(code, 2)
        self.assertEqual(result["status"], "error")


if __name__ == "__main__":
    unittest.main()

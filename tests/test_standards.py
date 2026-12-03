"""Regression checks for identifier permanence, traceability and generated drift."""
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from build_standards import ROOT, generated_outputs, load_records, read_yaml, write_outputs


class RegistryIntegrityTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        shutil.copytree(ROOT / "standards", self.root / "standards")
        shutil.copytree(ROOT / "docs", self.root / "docs")
        self.path = self.root / "standards/competencies/OMS-00-FIT-006.yaml"

    def change_record(self, **changes):
        record = read_yaml(self.path)
        record.update(changes)
        self.path.write_text(json.dumps(record), encoding="utf-8")

    def test_allocated_record_cannot_disappear(self):
        self.path.unlink()
        with self.assertRaisesRegex(ValueError, "retain records"):
            load_records(self.root)

    def test_retired_identifier_cannot_be_reactivated(self):
        ledger_path = self.root / "standards/identifier-ledger.yaml"
        ledger = read_yaml(ledger_path)
        ledger["retired_ids"].append("OMS-00-FIT-006")
        ledger_path.write_text(json.dumps(ledger), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "cannot be reused"):
            load_records(self.root)

    def test_filename_cannot_claim_another_id(self):
        self.path.rename(self.path.with_name("OMS-00-FIT-099.yaml"))
        with self.assertRaisesRegex(ValueError, "filename mismatch"):
            load_records(self.root)

    def test_broken_teaching_reference_is_rejected(self):
        self.change_record(source_section="00-physical-fitness/index.md#does-not-exist")
        with self.assertRaisesRegex(ValueError, "Missing instructional heading"):
            load_records(self.root)

    def test_prerequisite_cycle_is_rejected(self):
        self.change_record(prerequisites=["OMS-00-FIT-006"])
        with self.assertRaisesRegex(ValueError, "Cyclic prerequisite"):
            load_records(self.root)

    def test_missing_prerequisite_is_rejected(self):
        self.change_record(prerequisites=["OMS-00-FIT-999"])
        with self.assertRaisesRegex(ValueError, "Missing or retired prerequisite"):
            load_records(self.root)

    def test_review_status_needs_review_evidence(self):
        from jsonschema.exceptions import ValidationError
        self.change_record(status="established")
        with self.assertRaises(ValidationError):
            load_records(self.root)

    def test_duplicate_yaml_keys_are_rejected(self):
        self.path.write_text("id: OMS-00-FIT-006\nid: OMS-00-FIT-099\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Duplicate YAML key"):
            load_records(self.root)

    def test_generated_drift_is_detected_without_writing(self):
        outputs = generated_outputs(load_records(self.root), self.root)
        write_outputs(outputs)
        path = self.root / "docs/appendices/assessments.md"
        path.write_text("Manual drift\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "stale"):
            write_outputs(outputs, check=True)
        self.assertEqual(path.read_text(encoding="utf-8"), "Manual drift\n")

    def test_retired_criteria_are_not_published_as_active_assessments(self):
        records = load_records(self.root)
        retired = next(r for r in records if r["id"] == "OMS-00-FIT-001")
        self.assertEqual(retired["status"], "deprecated")
        self.assertTrue(retired["assessment"]["criteria"])
        outputs = generated_outputs(records, self.root)
        current = outputs[self.root / "docs/00-physical-fitness/assessments.md"]
        self.assertNotIn("OMS-00-FIT-001", current)
        self.assertIn("OMS-00-FIT-008", current)
        self.assertNotIn("## OMS-00-FIT-001", outputs[self.root / "docs/appendices/assessments.md"])

    def test_benchmark_targets_flow_to_both_generated_views(self):
        records = load_records(self.root)
        record = next(r for r in records if r["id"] == "OMS-00-FIT-008")
        record["benchmark"]["targets"][0]["requirement"] = "Changed canonical benchmark target"
        outputs = generated_outputs(records, self.root)
        for name in ["docs/00-physical-fitness/benchmarks.md", "docs/appendices/assessments.md",
                     "docs/00-physical-fitness/index.md"]:
            self.assertIn("Changed canonical benchmark target", outputs[self.root / name])

    def test_manual_views_omit_external_citations_but_retain_provenance(self):
        records = load_records(self.root)
        record = next(r for r in records if r["id"] == "OMS-00-FIT-007")
        self.assertTrue(record["references"])
        self.assertTrue(record["benchmark"]["source_url"])
        for text in generated_outputs(records, self.root).values():
            self.assertNotIn("https://", text)
            self.assertNotIn("### References", text)
            self.assertNotIn("[Official source]", text)


if __name__ == "__main__":
    unittest.main()

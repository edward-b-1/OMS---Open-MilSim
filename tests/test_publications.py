"""Publication metadata must distinguish evidence and remain traceable to OMS."""
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from build_standards import ROOT, read_yaml
from build_publications import load_register


class PublicationIntegrityTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        shutil.copytree(ROOT / "research", self.root / "research")
        shutil.copytree(ROOT / "docs", self.root / "docs")
        self.path = self.root / "research/publication-register.yaml"
        self.data = read_yaml(self.path)

    def save(self):
        self.path.write_text(json.dumps(self.data), encoding="utf-8")

    def test_duplicate_entry_is_rejected(self):
        self.data["publications"].append(self.data["publications"][0])
        self.save()
        with self.assertRaisesRegex(ValueError, "Duplicate publication key"):
            load_register(self.root)

    def test_unofficial_source_is_rejected(self):
        self.data["publications"][0]["official_url"] = "https://gov.uk.example.com/manual.pdf"
        self.save()
        with self.assertRaisesRegex(ValueError, "Non-official publication source"):
            load_register(self.root)

    def test_missing_oms_section_is_rejected(self):
        self.data["publications"][0]["relevant_oms_sections"] = ["missing.md"]
        self.save()
        with self.assertRaisesRegex(ValueError, "Missing OMS section"):
            load_register(self.root)


if __name__ == "__main__":
    unittest.main()

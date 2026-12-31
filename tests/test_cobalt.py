"""Regression checks for the public Co(II) exercise and its frozen PDFs."""
import importlib.util
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import fitz

CASE = Path(__file__).resolve().parents[1] / "examples" / "cobalt"
spec = importlib.util.spec_from_file_location("cobalt_example", CASE / "verify.py")
verify = importlib.util.module_from_spec(spec)
spec.loader.exec_module(verify)


class CobaltExample(unittest.TestCase):
    def test_distinct_measurements(self):
        scan, standards, _ = verify.tables(CASE / "records.md")
        self.assertEqual(max(scan, key=lambda row: row[1]), [500, 0.740])
        self.assertEqual(standards[0], [1, 0.150, 0.724, 18.9])
        # Changing the scan alone must not change the standard curve.
        text = (CASE / "records.md").read_text(encoding="utf-8")
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "data.md"
            path.write_text(text.replace("0.740", "0.810"), encoding="utf-8")
            self.assertAlmostEqual(verify.calculate(path)["slope"], 0.24147 / 0.0495)

    def test_fit_and_transmittance(self):
        r = verify.calculate()
        self.assertAlmostEqual(r["slope"], 4.878181818181818)
        self.assertAlmostEqual(max(r["residuals"]), 0.454 - 0.090 * r["slope"])
        self.assertEqual([round(t, 1) for t in r["transmission"]],
                         [18.9, 26.2, 35.2, 50.7, 71.0])
        self.assertAlmostEqual(r["dilution_transmission"][-1], 36.30780548)

    def test_dilution(self):
        r = verify.calculate()
        self.assertEqual(r["absorbance"], 0.440)
        self.assertAlmostEqual(r["factor"], 16 / 3)
        self.assertAlmostEqual(r["diluted"], 0.09019754)
        self.assertAlmostEqual(r["original"], 0.48105355)

    def test_ambiguous_dilution_needs_review(self):
        text = (CASE / "records.md").read_text(encoding="utf-8")
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "data.md"
            for change in (text.replace("0.632", "0.450"), text.replace("0.440", "0.501")):
                path.write_text(change, encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "需单独判断"):
                    verify.calculate(path)

    def test_evidence_in_discussion(self):
        r = verify.calculate()
        self.assertAlmostEqual(r["predicted_second"], 0.945)
        self.assertEqual([round(x, 3) for x in r["av"]], [5.67, 6.72, 6.64, 6.952, 7.04])
        self.assertEqual(round(r["r2"], 4), 0.9985)

    def test_archive(self):
        record = json.loads((CASE / "run.json").read_text(encoding="utf-8"))
        verify.verify_files()
        self.assertEqual(set(record["sha256"]), {
            "handout.md", "records.md", "prompt.txt", "direct.pdf", "skill.pdf", "figures.pdf"
        })
        for name in ("direct.pdf", "skill.pdf", "figures.pdf"):
            with fitz.open(CASE / name) as doc:
                self.assertEqual(len(doc), record["pages"][name])
                self.assertFalse(doc.needs_pass)
                self.assertEqual(doc.embfile_count(), 0)
                self.assertTrue(all(p.get_text().strip() for p in doc))

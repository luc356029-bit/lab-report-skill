"""Guard the example's recorded values and the basis for using the reread."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

import fitz

CASE = Path(__file__).resolve().parents[1] / "examples" / "comparison"
sys.path.insert(0, str(CASE))
from recalculate import calculate, RECORDS


class Comparison(unittest.TestCase):
    def test_both_reports_and_alternative_reading(self):
        values = calculate()
        self.assertAlmostEqual(values["mean"], 0.406)
        self.assertAlmostEqual(values["slope"], 0.08005)
        self.assertAlmostEqual(values["intercept"], 0.0028)
        self.assertAlmostEqual(values["delta"], (0.448 - 0.407) / 3 * 5 / 0.08005)
        self.assertEqual(round(values["result"], 1), 25.2)
        self.assertEqual(round(values["other"], 1), 26.0)
        for name in ("direct.pdf", "skill.pdf"):
            with self.subTest(name=name), fitz.open(CASE / name) as pdf:
                self.assertEqual(len(pdf), 2)
                for number in ("0.448", "0.407", "0.08005", "25.2"):
                    self.assertIn(number, pdf[1].get_text())

    def test_changed_record_requires_reassessment(self):
        with TemporaryDirectory() as tmp:
            changed = Path(tmp) / "changed.csv"
            text = RECORDS.read_text(encoding="utf-8")
            changed.write_text(text.replace("未换液", "已换液"), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "复读条件"):
                calculate(changed)

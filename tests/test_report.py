"""Offline regression checks against the published V8.3 scripts."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import random
import shutil
import sys
from tempfile import TemporaryDirectory
import unittest

import fitz

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "physical-chemistry-lab-report-v8"
sys.path[:0] = [str(SKILL / "scripts"), str(ROOT / "tests" / "fixtures")]
import check_continuation
import lab
import proof
import route
from render_fixture import run


class Inputs(unittest.TestCase):
    def test_fit_and_limits(self):
        line = lab.fit([1, 2, 3], [1, 3, 5])
        self.assertEqual((line.slope, line.intercept), (2, -1))
        self.assertEqual(line.inverse(4), 2.5)
        with self.assertRaises(ValueError):
            line.inverse(6)
        with self.assertRaises(ValueError):
            lab.fit([1, 1], [2, 3])

    def test_no_silent_imputation(self):
        for x in [None, "", "nan", float("inf"), True]:
            with self.subTest(x=x), self.assertRaises(ValueError):
                lab.num(x)

    def test_order_and_interpolation(self):
        self.assertEqual(lab.interp([4, 2], [7, 5], 3), 6)
        for x in [[1, 3, 2], [1, 1, 2], [4, 5, 6]]:
            with self.subTest(x=x), self.assertRaises(ValueError):
                lab.interp(x, [10, 20, 30], 2)

    def test_uncertainty(self):
        s = lab.sample([1, 2, 3], limit=1)
        self.assertAlmostEqual(s.sd, 1)
        self.assertAlmostEqual(s.ua, (1 / 3) ** 0.5)
        self.assertAlmostEqual(s.u, (2 / 3) ** 0.5)

    def test_only_one_focus_per_case(self):
        source = (SKILL / "references/discussion.md").read_text(encoding="utf-8")
        pairs = []
        for draw in route.draws(3, random.Random(8)):
            text = route.specialize(source, draw)
            pair = []
            for pool in [route.NORMAL, route.ABNORMAL]:
                found = [k for k in pool if f"- {k}　" in text]
                self.assertEqual(len(found), 1)
                pair.append(found[0])
            pairs.append(pair)
        self.assertEqual([len(set(col)) for col in zip(*pairs)], [3, 3])


class PrintChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.root = Path(tmp.name)
        with redirect_stdout(StringIO()):
            cls.original = run(cls.root)

    def test_calibration_and_both_editions(self):
        # Independent calculation from the five standards and the dilution record.
        self.assertAlmostEqual(self.original, (0.406 - 0.0028) * 5 / 0.08005)
        for name in ["prelab", "direct", "continued"]:
            report = self.root / name
            info = json.loads((report / "proof/checks.json").read_text(encoding="utf-8"))
            self.assertEqual(info["errors"] + info["inspect"], [])
            if name == "prelab":
                with fitz.open(report / "prelab.pdf") as doc:
                    self.assertNotIn("0.406", "".join(p.get_text() for p in doc))
            else:
                self.assertEqual(len(info["matched_blocks"]), 2)
                with fitz.open(report / "report.pdf") as doc:
                    self.assertIn("25.2", "".join(p.get_text() for p in doc))

    def test_changed_first_page(self):
        altered = self.root / "changed.pdf"
        with fitz.open(self.root / "continued/report.pdf") as doc:
            doc[0].draw_rect((80, 90, 95, 105), fill=(0, 0, 0))
            doc.save(altered)
        with self.assertRaisesRegex(SystemExit, "打印图像不同"):
            check_continuation.check(self.root / "prelab/prelab.pdf", altered)

    def test_altered_detachable_table(self):
        other = self.root / "modified"
        other.mkdir()
        for name in ["layout.json", "report.pdf"]:
            shutil.copy(self.root / "direct" / name, other)
        layout = json.loads((other / "layout.json").read_text(encoding="utf-8"))
        pos = next(row["figures"] for row in layout if row["kind"] == "table")
        x, y = pos["box"][:2]
        with fitz.open(self.root / "direct/figures.pdf") as doc:
            doc[pos["page"]-1].draw_rect((x+30, y+30, x+40, y+40), fill=(0, 0, 0))
            doc.save(other / "figures.pdf")
        with redirect_stdout(StringIO()):
            self.assertTrue(proof.check(other))
        info = json.loads((other / "proof/checks.json").read_text(encoding="utf-8"))
        self.assertTrue(any("印刷内容有差异" in msg for _, msg in info["errors"]))


if __name__ == "__main__":
    unittest.main()

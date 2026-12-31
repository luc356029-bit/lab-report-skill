"""Tests for the three linked titrations and archive integrity."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import unittest

CASE = Path(__file__).resolve().parents[1] / "examples" / "titration"
SPEC = spec_from_file_location("titration", CASE / "verify.py")
lab = module_from_spec(SPEC)
SPEC.loader.exec_module(lab)


class Titration(unittest.TestCase):
    def test_archive(self):
        lab.check_archive()

    def test_curves(self):
        curves = lab.read_curves()
        self.assertEqual([len(c) for c in curves.values()], [31, 31, 36])
        self.assertEqual(curves["A_pH"][2], "1306")
        result = [lab.midpoint(k, v) for k, v in curves.items()]
        self.assertEqual([x for x, _ in result], [18.5, 20.5, 28.5])
        self.assertEqual([round(y, 2) for _, y in result], [6.92, 4.40, 4.60])

    def test_reject_unreviewed_outlier(self):
        curve = lab.read_curves()["B_pH"]
        curve[2] = "1306"
        with self.assertRaises(ValueError):
            lab.midpoint("B_pH", curve)

    def test_fixed_vs_variable_standardization(self):
        b, c = lab.reference_volumes(18.5)
        self.assertAlmostEqual(b, 19.9509803922)
        self.assertAlmostEqual(c, 28.2638888889)
        self.assertLess(b, 20)
        self.assertTrue(28 <= c <= 29)
        self.assertTrue(20 < lab.reference_volumes(18.6)[0] < 21)
        self.assertLess(lab.calculate(18, 21, 28.5)[1], 204)
        self.assertGreater(lab.calculate(19, 20, 28.5)[1], 204)

    def test_implied_concentrations(self):
        cb, cc = lab.implied_base(20.5, 28.5)
        self.assertEqual((round(cb, 4), round(cc, 4)), (0.1578, 0.1608))
        self.assertAlmostEqual(lab.calculate(3/cb, 20.5, 28.5)[1], 204)
        self.assertAlmostEqual(lab.calculate(3/cc, 20.5, 28.5)[2], 5)
        self.assertLess(cb, cc)

    def test_propagation(self):
        k, m, w, dm, dw = lab.calculate(18.5, 20.5, 28.5)
        self.assertAlmostEqual(k, 3/18.5)
        self.assertAlmostEqual(m, 198.5365853659)
        self.assertAlmostEqual(w, 5.0417690418)
        self.assertAlmostEqual(dm, 2.678144, places=5)
        self.assertAlmostEqual(dw, 0.835381, places=5)
        k2, m2, w2, *_ = lab.calculate(19, 20.5, 28.5)
        self.assertLess(k2, k)
        self.assertGreater(m2, m)
        self.assertLess(w2, w)

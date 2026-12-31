"""Check that the public comparison contains the original two supplied reports."""
from pathlib import Path
import hashlib
import unittest

import fitz
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
CASE = ROOT / "examples" / "xrd"


class XRDComparison(unittest.TestCase):
    def test_original_pdfs(self):
        for name, pages, sha in (
            ("direct", 3, "fb88e9c4a7d1a8ba936a5b462826b586763120d700221ae9814ce7a433242b93"),
            ("skill", 4, "170dea280707105b1c0eaf769bfe1d7b9d99092094285032f996c2d2bb7d9d9a"),
        ):
            path = CASE / (name + ".pdf")
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), sha)
            with fitz.open(path) as pdf:
                self.assertEqual(len(pdf), pages)
                self.assertIn("晶体结构分析", pdf[0].get_text())

    def test_prompt_and_previews(self):
        self.assertEqual((CASE / "prompt.txt").read_text(encoding="utf-8").strip(),
                         "根据讲义和实验数据，写一份实验一《晶体结构分析》的完整实验报告，输出 PDF。")
        for role in ("data", "discussion"):
            sizes = []
            for name in ("direct", "skill"):
                with Image.open(CASE / f"{name}-{role}.png") as preview:
                    sizes.append(preview.size)
                    self.assertGreater(preview.height, 300)
            self.assertEqual(sizes[0][0], sizes[1][0])

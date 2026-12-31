"""Check what a user gets when an agent installs only the skill directory."""
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

SKILL = Path(__file__).resolve().parents[1] / "physical-chemistry-lab-report-v8"


class StandaloneInstall(unittest.TestCase):
    def test_install_without_repository(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            installed = shutil.copytree(SKILL, root / "skills" / SKILL.name)
            self.assertTrue((installed / "requirements.txt").is_file())
            command = [sys.executable, "-B", str(installed / "scripts/check_install.py")]
            result = subprocess.run(command, cwd=root, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertFalse(list(installed.rglob("*.pdf")))

            (installed / "references/quant.md").unlink()
            result = subprocess.run(command, cwd=root, capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("references/quant.md", result.stderr)

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "mini-god" / "source" / "tpm-detect" / "tpm_detect.py"
)


class TpmDetectTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmpdir.cleanup)
        self.root = Path(self.tmpdir.name)

    def run_scan(self, sysfs_tpm=None, dev_dir=None):
        cmd = [sys.executable, str(SCRIPT)]
        if sysfs_tpm is not None:
            cmd.extend(["--sysfs-tpm", str(sysfs_tpm)])
        if dev_dir is not None:
            cmd.extend(["--dev-dir", str(dev_dir)])

        res = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        return res.returncode, json.loads(res.stdout)

    def test_tpm20_fixture(self):
        tpm_dir = self.root / "sysfs_tpm"
        (tpm_dir / "tpm0").mkdir(parents=True)
        (tpm_dir / "tpm0" / "tpm_version_major").write_text("2\n", encoding="ascii")

        dev_dir = self.root / "dev_nodes"
        dev_dir.mkdir()
        (dev_dir / "tpm0").touch()
        (dev_dir / "tpmrm0").touch()

        code, out = self.run_scan(sysfs_tpm=tpm_dir, dev_dir=dev_dir)
        self.assertEqual(code, 0)
        self.assertEqual(out["status"], "detected")
        self.assertTrue(out["tpm_present"])
        self.assertEqual(out["tpm_version"], "2.0")
        self.assertIn("/dev/tpm0", out["device_nodes"])
        self.assertIn("/dev/tpmrm0", out["device_nodes"])

    def test_tpm12_fixture(self):
        tpm_dir = self.root / "sysfs_tpm12"
        (tpm_dir / "tpm0").mkdir(parents=True)
        (tpm_dir / "tpm0" / "tpm_version_major").write_text("1\n", encoding="ascii")

        dev_dir = self.root / "dev_nodes12"
        dev_dir.mkdir()
        (dev_dir / "tpm0").touch()

        code, out = self.run_scan(sysfs_tpm=tpm_dir, dev_dir=dev_dir)
        self.assertEqual(code, 0)
        self.assertEqual(out["status"], "detected")
        self.assertTrue(out["tpm_present"])
        self.assertEqual(out["tpm_version"], "1.2")
        self.assertIn("/dev/tpm0", out["device_nodes"])
        self.assertNotIn("/dev/tpmrm0", out["device_nodes"])

    def test_no_tpm_fixture(self):
        tpm_dir = self.root / "sysfs_empty"
        tpm_dir.mkdir()
        dev_dir = self.root / "dev_empty"
        dev_dir.mkdir()

        code, out = self.run_scan(sysfs_tpm=tpm_dir, dev_dir=dev_dir)
        self.assertEqual(code, 0)
        self.assertEqual(out["status"], "none")
        self.assertFalse(out["tpm_present"])
        self.assertEqual(out["tpm_version"], "none")
        self.assertEqual(out["device_nodes"], [])

    def test_missing_sysfs_reports_error(self):
        missing = self.root / "missing_tpm"
        code, out = self.run_scan(sysfs_tpm=missing)
        self.assertEqual(code, 1)
        self.assertTrue(out["errors"])
        self.assertEqual(out["status"], "unreadable")

    def test_host_tpm_detection(self):
        # Scan without explicit parameters uses host fallback
        code, out = self.run_scan()
        self.assertEqual(code, 0)
        self.assertIn(out["status"], ("detected", "none"))
        self.assertIsInstance(out["tpm_present"], bool)


if __name__ == "__main__":
    unittest.main()

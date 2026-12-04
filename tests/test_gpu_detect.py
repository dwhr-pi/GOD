import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "mini-god" / "source" / "gpu-detect" / "gpu_detect.py"
)


class GpuDetectTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)

    def add_device(self, address, pci_class):
        device = self.root / address
        device.mkdir()
        (device / "class").write_text(pci_class + "\n", encoding="ascii")
        (device / "vendor").write_text("0x1234\n", encoding="ascii")
        (device / "device").write_text("0xabcd\n", encoding="ascii")
        return device

    def scan(self, root):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--pci-root", str(root)],
            capture_output=True,
            text=True,
            timeout=10,
        )
        return result.returncode, json.loads(result.stdout)

    def test_detects_gpu_and_excludes_network_device(self):
        self.add_device("0000-01-00.0", "0x030200")
        self.add_device("0000-02-00.0", "0x020000")
        code, result = self.scan(self.root)
        self.assertEqual(code, 0)
        self.assertEqual(result["status"], "detected")
        self.assertEqual(result["devices"], [{
            "address": "0000-01-00.0",
            "class": "0x030200",
            "vendor_id": "0x1234",
            "device_id": "0xabcd",
        }])

    def test_no_display_controller(self):
        self.add_device("0000-02-00.0", "0x020000")
        self.assertEqual(self.scan(self.root), (0, {
            "status": "none", "devices": [], "errors": [],
        }))

    def test_missing_pci_root(self):
        code, result = self.scan(self.root / "missing")
        self.assertEqual(code, 1)
        self.assertEqual(result["status"], "unreadable")
        self.assertTrue(result["errors"])

    def test_incomplete_gpu_data_preserves_readable_devices(self):
        self.add_device("0000-01-00.0", "0x030000")
        incomplete = self.add_device("0000-02-00.0", "0x030000")
        (incomplete / "vendor").unlink()
        code, result = self.scan(self.root)
        self.assertEqual(code, 1)
        self.assertEqual(result["status"], "partial")
        self.assertEqual(len(result["devices"]), 1)
        self.assertIn("0000-02-00.0", result["errors"][0])

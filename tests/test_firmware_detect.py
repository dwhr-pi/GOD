import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "mini-god" / "source" / "firmware-detect" / "firmware_detect.py"
)


class FirmwareDetectTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmpdir.cleanup)
        self.root = Path(self.tmpdir.name)

    def run_scan(self, sysfs_efi=None, sysfs_dmi=None, efivars=None):
        cmd = [sys.executable, str(SCRIPT)]
        if sysfs_efi is not None:
            cmd.extend(["--sysfs-efi", str(sysfs_efi)])
        if sysfs_dmi is not None:
            cmd.extend(["--sysfs-dmi", str(sysfs_dmi)])
        if efivars is not None:
            cmd.extend(["--efivars", str(efivars)])

        res = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        return res.returncode, json.loads(res.stdout)

    def test_uefi_secureboot_enabled(self):
        efi_dir = self.root / "sysfs_efi"
        efi_dir.mkdir()
        (efi_dir / "fw_platform_size").write_text("64\n", encoding="ascii")

        ev_dir = efi_dir / "efivars"
        ev_dir.mkdir()
        # 4 attribute bytes + data byte 1 (enabled)
        (ev_dir / "SecureBoot-8be4df61-93ca-11d2-aa0d-00e098032b8c").write_bytes(bytes([0, 0, 0, 0, 1]))

        dmi_dir = self.root / "sysfs_dmi"
        dmi_dir.mkdir()
        (dmi_dir / "bios_vendor").write_text("American Megatrends Inc.\n", encoding="ascii")
        (dmi_dir / "bios_version").write_text("2.20.1271\n", encoding="ascii")
        (dmi_dir / "bios_date").write_text("04/15/2023\n", encoding="ascii")

        code, out = self.run_scan(sysfs_efi=efi_dir, sysfs_dmi=dmi_dir, efivars=ev_dir)
        self.assertEqual(code, 0)
        self.assertEqual(out["status"], "detected")
        self.assertEqual(out["firmware_type"], "uefi")
        self.assertEqual(out["platform_size_bits"], 64)
        self.assertEqual(out["secure_boot"], "enabled")
        self.assertEqual(out["bios_vendor"], "American Megatrends Inc.")
        self.assertEqual(out["bios_version"], "2.20.1271")

    def test_uefi_secureboot_disabled(self):
        efi_dir = self.root / "sysfs_efi_dis"
        efi_dir.mkdir()
        (efi_dir / "fw_platform_size").write_text("64\n", encoding="ascii")

        ev_dir = efi_dir / "efivars"
        ev_dir.mkdir()
        # 4 attribute bytes + data byte 0 (disabled)
        (ev_dir / "SecureBoot-8be4df61-93ca-11d2-aa0d-00e098032b8c").write_bytes(bytes([0, 0, 0, 0, 0]))

        code, out = self.run_scan(sysfs_efi=efi_dir, efivars=ev_dir)
        self.assertEqual(code, 0)
        self.assertEqual(out["firmware_type"], "uefi")
        self.assertEqual(out["secure_boot"], "disabled")

    def test_legacy_bios_fixture(self):
        # Legacy BIOS: DMI exists, but sysfs_efi does not exist
        dmi_dir = self.root / "sysfs_dmi_bios"
        dmi_dir.mkdir()
        (dmi_dir / "bios_vendor").write_text("SeaBIOS\n", encoding="ascii")
        (dmi_dir / "bios_version").write_text("rel-1.16.0\n", encoding="ascii")

        non_existent_efi = self.root / "no_efi"

        code, out = self.run_scan(sysfs_efi=non_existent_efi, sysfs_dmi=dmi_dir)
        self.assertEqual(code, 0)
        self.assertEqual(out["status"], "detected")
        self.assertEqual(out["firmware_type"], "bios")
        self.assertEqual(out["secure_boot"], "unsupported")
        self.assertEqual(out["bios_vendor"], "SeaBIOS")

    def test_missing_dmi_reports_error(self):
        missing = self.root / "missing_dmi"
        code, out = self.run_scan(sysfs_dmi=missing)
        self.assertEqual(code, 1)
        self.assertTrue(out["errors"])
        self.assertEqual(out["status"], "unreadable")

    def test_host_firmware_detection(self):
        # Scan without explicit parameters uses host fallback
        code, out = self.run_scan()
        self.assertEqual(code, 0)
        self.assertIn(out["status"], ("detected", "none"))
        self.assertIn(out["firmware_type"], ("uefi", "bios", "unknown"))
        self.assertEqual(out["status"] == "none", out["firmware_type"] == "unknown")
        self.assertIn(out["secure_boot"], ("enabled", "disabled", "unsupported", "unknown"))


if __name__ == "__main__":
    unittest.main()

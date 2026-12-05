import json
import platform
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "installer" / "installer_engine.py"
sys.path.insert(0, str(SCRIPT.parent))
import installer_engine as ie
import storage_engine as se


class InstallerEngineTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmpdir.cleanup)
        self.root = Path(self.tmpdir.name)

    def test_full_pipeline_dry_run_uefi(self):
        staging = self.root / "staging_uefi"
        engine = ie.InstallerEngine(
            target_disk="/dev/sdb",
            disk_size_gib=32.0,
            firmware="uefi",
            dry_run=True,
        )

        report = engine.run_full_installation(staging_dir=staging)

        # 1. Pipeline Status
        self.assertEqual(report["status"], "PASS")
        self.assertTrue(report["dry_run"])
        self.assertEqual(report["firmware"], "uefi")

        # 2. Partition plan validation
        plan = report["partition_plan"]
        self.assertEqual(plan["table_type"], "gpt")
        self.assertEqual(len(plan["partitions"]), 4)

        # 3. Target root check
        sys_root = staging / "target_root"
        self.assertTrue(sys_root.is_dir())

        # 4. Bootloader check
        grub_file = sys_root / "boot" / "efi" / "boot" / "grub" / "grub.cfg"
        self.assertTrue(grub_file.is_file())
        grub_text = grub_file.read_text(encoding="utf-8")
        self.assertIn("GOD – General Operation Device", grub_text)

        # 5. First-boot validator hook check
        validator = sys_root / "etc" / "god" / "first_boot_validation.py"
        self.assertTrue(validator.is_file())

        # 6. Report JSON check
        rep_file = staging / "installation_report.json"
        self.assertTrue(rep_file.is_file())

    def test_full_pipeline_dry_run_legacy_bios(self):
        staging = self.root / "staging_bios"
        engine = ie.InstallerEngine(
            target_disk="/dev/sdc",
            disk_size_gib=16.0,
            firmware="bios",
            dry_run=True,
        )

        report = engine.run_full_installation(staging_dir=staging)
        self.assertEqual(report["status"], "PASS")
        self.assertEqual(report["firmware"], "bios")
        self.assertEqual(report["partition_plan"]["table_type"], "mbr")

    def test_host_protection_aborts_pipeline(self):
        if platform.system() == "Windows":
            engine = ie.InstallerEngine(target_disk="C:\\", dry_run=True)
            with self.assertRaises(se.HostProtectionError):
                engine.run_full_installation(staging_dir=self.root / "unsafe")

    def test_first_boot_validator_execution(self):
        script_code = ie.generate_first_boot_validator_script()
        val_path = self.root / "first_boot_validation.py"
        val_path.write_text(script_code, encoding="utf-8")

        res = subprocess.run([sys.executable, str(val_path)], capture_output=True, text=True, timeout=10)
        self.assertEqual(res.returncode, 0)
        out = json.loads(res.stdout)
        self.assertEqual(out["first_boot_status"], "PASS")
        self.assertTrue(any(c["check"] == "root_filesystem" for c in out["checks"]))


if __name__ == "__main__":
    unittest.main()

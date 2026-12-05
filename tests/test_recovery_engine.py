import json
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "recovery" / "recovery_engine.py"
import sys
sys.path.insert(0, str(SCRIPT.parent))
import recovery_engine as re


class RecoveryEngineTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmpdir.cleanup)
        self.root = Path(self.tmpdir.name)

        # Set up a mock installed system
        self.sys_root = self.root / "system_root"
        self.esp_root = self.sys_root / "boot" / "efi"
        (self.sys_root / "boot").mkdir(parents=True)
        (self.sys_root / "etc").mkdir(parents=True)
        (self.esp_root / "boot" / "grub").mkdir(parents=True)

    def test_repair_missing_grub_cfg(self):
        # 1. Simulate valid fstab, but missing grub.cfg
        fstab = self.sys_root / "etc" / "fstab"
        fstab.write_text("LABEL=GOD_ROOT / ext4 defaults 0 1\n", encoding="utf-8")

        grub = self.esp_root / "boot" / "grub" / "grub.cfg"
        self.assertFalse(grub.exists())

        engine = re.RecoveryEngine(
            target_sys_root=self.sys_root,
            esp_root=self.esp_root,
            dry_run=False,
            confirmed=True,
        )
        report = engine.run_full_recovery(out_dir=self.root / "logs")

        # Must detect missing grub, generate plan, repair it and pass retest
        self.assertEqual(report["overall_status"], "PASS")
        self.assertTrue(grub.is_file())
        grub_content = grub.read_text(encoding="utf-8")
        self.assertIn("GOD – General Operation Device", grub_content)
        self.assertTrue(any(d["id"] == "DIAG_MISSING_GRUB_CFG" for d in report["initial_diagnoses"]))

    def test_repair_invalid_fstab_with_backup(self):
        # 1. Simulate broken fstab and valid grub
        fstab = self.sys_root / "etc" / "fstab"
        fstab.write_text("UUID=INVALID / ext4 defaults 0 1\n", encoding="utf-8")

        grub = self.esp_root / "boot" / "grub" / "grub.cfg"
        grub.write_text("menuentry 'GOD' { linux /vmlinuz }\n", encoding="utf-8")

        engine = re.RecoveryEngine(
            target_sys_root=self.sys_root,
            esp_root=self.esp_root,
            dry_run=False,
            confirmed=True,
        )
        report = engine.run_full_recovery(out_dir=self.root / "logs")

        self.assertEqual(report["overall_status"], "PASS")

        # Verify fstab was repaired
        fixed_fstab = fstab.read_text(encoding="utf-8")
        self.assertIn("LABEL=GOD_ROOT", fixed_fstab)
        self.assertNotIn("UUID=INVALID", fixed_fstab)

        # Verify pre-repair backup was created
        self.assertTrue(len(report["backups"]) > 0)
        bak_file = Path(report["backups"][0])
        self.assertTrue(bak_file.is_file())
        self.assertIn("UUID=INVALID", bak_file.read_text(encoding="utf-8"))

    def test_dry_run_prevents_disk_modification(self):
        # fstab missing
        fstab = self.sys_root / "etc" / "fstab"
        self.assertFalse(fstab.exists())

        engine = re.RecoveryEngine(
            target_sys_root=self.sys_root,
            esp_root=self.esp_root,
            dry_run=True,
            confirmed=False,
        )
        report = engine.run_full_recovery(out_dir=self.root / "logs")

        self.assertEqual(report["overall_status"], "SIMULATED_PASS")
        # fstab must NOT have been written
        self.assertFalse(fstab.exists())

    def test_unconfirmed_blocks_execution(self):
        engine = re.RecoveryEngine(
            target_sys_root=self.sys_root,
            esp_root=self.esp_root,
            dry_run=False,
            confirmed=False,
        )
        report = engine.run_full_recovery(out_dir=self.root / "logs")
        self.assertEqual(report["overall_status"], "PENDING_CONFIRMATION")


if __name__ == "__main__":
    unittest.main()

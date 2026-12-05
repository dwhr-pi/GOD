import tarfile
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "bootmanager" / "boot_manager.py"
import sys
sys.path.insert(0, str(SCRIPT.parent))
import boot_manager as bm


class BootManagerTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmpdir.cleanup)
        self.root = Path(self.tmpdir.name)

    def test_default_boot_entries(self):
        entries = bm.scan_multiboot_targets()
        self.assertGreaterEqual(len(entries), 3)
        ids = [e["id"] for e in entries]
        self.assertIn("god-runtime", ids)
        self.assertIn("god-recovery", ids)
        self.assertIn("god-safe", ids)

    def test_multiboot_scan_detects_windows_and_debian(self):
        mock_esp = self.root / "mock_esp"
        win_boot = mock_esp / "EFI" / "Microsoft" / "Boot"
        win_boot.mkdir(parents=True)
        (win_boot / "bootmgfw.efi").touch()

        deb_boot = mock_esp / "EFI" / "debian"
        deb_boot.mkdir(parents=True)
        (deb_boot / "grubx64.efi").touch()

        entries = bm.scan_multiboot_targets(esp_root=mock_esp)
        ids = [e["id"] for e in entries]
        self.assertIn("windows-boot-manager", ids)
        self.assertIn("debian-grub", ids)

    def test_backup_efi_configuration(self):
        mock_esp = self.root / "esp_for_backup"
        efi_dir = mock_esp / "EFI" / "test"
        efi_dir.mkdir(parents=True)
        (efi_dir / "sample.efi").write_bytes(b"mock-efi-binary")

        backup_dir = self.root / "backups"
        backup_tar = bm.backup_efi_configuration(mock_esp, backup_dir)
        self.assertIsNotNone(backup_tar)
        self.assertTrue(backup_tar.is_file())

        with tarfile.open(backup_tar, "r:gz") as tar:
            names = tar.getnames()
            self.assertTrue(any("sample.efi" in n for n in names))

    def test_generate_grub_config(self):
        entries = bm.scan_multiboot_targets()
        cfg = bm.generate_grub_config(entries, timeout_sec=10, default_id="god-runtime")
        self.assertIn("set default='god-runtime'", cfg)
        self.assertIn("set timeout=10", cfg)
        self.assertIn("menuentry 'GOD – General Operation Device'", cfg)
        self.assertIn("menuentry 'GOD Recovery", cfg)

    def test_generate_systemd_boot_entries(self):
        entries = bm.scan_multiboot_targets()
        loader_conf, entry_files = bm.generate_systemd_boot_entries(entries, timeout_sec=3)
        self.assertIn("timeout 3", loader_conf)
        self.assertIn("god-runtime.conf", entry_files)
        self.assertIn("title GOD – General Operation Device", entry_files["god-runtime.conf"])


if __name__ == "__main__":
    unittest.main()

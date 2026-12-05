import platform
import subprocess
import sys
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "installer" / "storage_engine.py"
sys.path.insert(0, str(SCRIPT.parent))
import storage_engine as se


class StorageEngineTests(unittest.TestCase):
    def test_plan_layout_16gb_uefi(self):
        size_bytes = 16 * 1024 * 1024 * 1024
        plan = se.plan_partition_layout(size_bytes, firmware_type="uefi")
        self.assertEqual(plan["table_type"], "gpt")
        self.assertEqual(plan["firmware_type"], "uefi")
        self.assertEqual(len(plan["partitions"]), 4)

        esp = plan["partitions"][0]
        self.assertEqual(esp["label"], "GOD_ESP")
        self.assertEqual(esp["filesystem"], "vfat")
        self.assertIn("esp", esp["flags"])

        root = plan["partitions"][3]
        self.assertEqual(root["label"], "GOD_ROOT")
        self.assertGreaterEqual(root["size_mib"], se.MIN_ROOT_MIB)

    def test_plan_layout_500gb_legacy_bios(self):
        size_bytes = 500 * 1024 * 1024 * 1024
        plan = se.plan_partition_layout(size_bytes, firmware_type="bios")
        self.assertEqual(plan["table_type"], "mbr")
        self.assertEqual(plan["firmware_type"], "bios")
        boot = plan["partitions"][0]
        self.assertEqual(boot["label"], "GOD_BOOT")
        self.assertEqual(boot["filesystem"], "ext4")

    def test_undersized_disk_raises_error(self):
        tiny_bytes = 8 * 1024 * 1024 * 1024  # 8 GiB < 14 GiB
        with self.assertRaises(se.StorageEngineError):
            se.plan_partition_layout(tiny_bytes)

    def test_host_protection_blocks_c_drive(self):
        if platform.system() == "Windows":
            with self.assertRaises(se.HostProtectionError):
                se.verify_target_safety("C:\\")
            with self.assertRaises(se.HostProtectionError):
                se.verify_target_safety("c:")

    def test_host_protection_allows_external(self):
        self.assertTrue(se.verify_target_safety("/dev/sdb"))
        self.assertTrue(se.verify_target_safety("/dev/sdc"))

    def test_generate_partition_commands(self):
        size_bytes = 32 * 1024 * 1024 * 1024
        plan = se.plan_partition_layout(size_bytes, firmware_type="uefi")
        cmds = se.generate_partition_commands(plan, "/dev/sdb")
        self.assertTrue(any("mklabel gpt" in c for c in cmds))
        self.assertTrue(any("mkpart GOD_ESP" in c for c in cmds))
        self.assertTrue(any("mkpart GOD_ROOT" in c for c in cmds))
        self.assertTrue(any("set 1 esp on" in c for c in cmds))


if __name__ == "__main__":
    unittest.main()

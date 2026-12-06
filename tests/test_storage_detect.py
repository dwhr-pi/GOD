import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "mini-god" / "source" / "storage-detect" / "storage_detect.py"
)


class StorageDetectTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmpdir.cleanup)
        self.root = Path(self.tmpdir.name)

    def run_scan(self, sysfs_block=None, mounts_path=None):
        cmd = [sys.executable, str(SCRIPT)]
        if sysfs_block is not None:
            cmd.extend(["--sysfs-block", str(sysfs_block)])
        if mounts_path is not None:
            cmd.extend(["--mounts", str(mounts_path)])

        res = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        return res.returncode, json.loads(res.stdout)

    def add_block_device(self, block_root, name, size_sectors, rotational=0, removable=0, ro=0, partitions=()):
        dev_dir = block_root / name
        dev_dir.mkdir(parents=True)
        (dev_dir / "size").write_text(f"{size_sectors}\n", encoding="ascii")
        q = dev_dir / "queue"
        q.mkdir()
        (q / "rotational").write_text(f"{rotational}\n", encoding="ascii")
        (dev_dir / "removable").write_text(f"{removable}\n", encoding="ascii")
        (dev_dir / "ro").write_text(f"{ro}\n", encoding="ascii")

        for pname, psize in partitions:
            pdir = dev_dir / pname
            pdir.mkdir()
            (pdir / "partition").write_text("1\n", encoding="ascii")
            (pdir / "size").write_text(f"{psize}\n", encoding="ascii")

        return dev_dir

    def test_sata_ssd_and_hdd_fixtures(self):
        block_dir = self.root / "sysfs_block"
        block_dir.mkdir()
        # sda: 500GB SSD (rotational=0) mit 2 Partitionen
        self.add_block_device(
            block_dir, "sda", size_sectors=1000000000, rotational=0, removable=0,
            partitions=[("sda1", 1000000), ("sda2", 999000000)]
        )
        # sdb: 2TB HDD (rotational=1)
        self.add_block_device(
            block_dir, "sdb", size_sectors=4000000000, rotational=1, removable=0,
            partitions=[("sdb1", 4000000000)]
        )

        code, out = self.run_scan(sysfs_block=block_dir)
        self.assertEqual(code, 0)
        self.assertEqual(out["status"], "detected")
        self.assertEqual(len(out["disks"]), 2)

        sda = next(d for d in out["disks"] if d["name"] == "sda")
        self.assertEqual(sda["type"], "SSD")
        self.assertEqual(sda["rotational"], 0)
        self.assertEqual(len(sda["partitions"]), 2)

        sdb = next(d for d in out["disks"] if d["name"] == "sdb")
        self.assertEqual(sdb["type"], "HDD")
        self.assertEqual(sdb["rotational"], 1)

    def test_nvme_fixture(self):
        block_dir = self.root / "sysfs_nvme"
        block_dir.mkdir()
        # nvme0n1: 1TB NVMe
        self.add_block_device(
            block_dir, "nvme0n1", size_sectors=2000000000, rotational=0,
            partitions=[("nvme0n1p1", 1000000), ("nvme0n1p2", 1999000000)]
        )

        code, out = self.run_scan(sysfs_block=block_dir)
        self.assertEqual(code, 0)
        self.assertEqual(out["status"], "detected")
        self.assertEqual(len(out["disks"]), 1)
        nvme = out["disks"][0]
        self.assertEqual(nvme["name"], "nvme0n1")
        self.assertEqual(nvme["type"], "NVMe")
        self.assertEqual(len(nvme["partitions"]), 2)

    def test_emmc_sd_card_fixture(self):
        block_dir = self.root / "sysfs_mmc"
        block_dir.mkdir()
        # mmcblk0: 32GB SD/eMMC (z.B. Raspberry Pi / DietPi)
        self.add_block_device(
            block_dir, "mmcblk0", size_sectors=62500000, rotational=0,
            partitions=[("mmcblk0p1", 500000), ("mmcblk0p2", 62000000)]
        )

        code, out = self.run_scan(sysfs_block=block_dir)
        self.assertEqual(code, 0)
        self.assertEqual(out["status"], "detected")
        mmc = out["disks"][0]
        self.assertEqual(mmc["type"], "eMMC/SD")

    def test_mounts_parsing(self):
        mounts_file = self.root / "proc_mounts"
        mounts_file.write_text(
            "sysfs /sys sysfs rw,nosuid,nodev,noexec,relatime 0 0\n"
            "proc /proc proc rw,nosuid,nodev,noexec,relatime 0 0\n"
            "tmpfs /run tmpfs rw,nosuid,nodev,noexec,relatime,size=1628180k 0 0\n"
            "/dev/sda2 / ext4 rw,relatime,errors=remount-ro 0 0\n"
            "/dev/sda1 /boot/efi vfat rw,relatime,fmask=0077,dmask=0077 0 0\n",
            encoding="utf-8"
        )
        block_dir = self.root / "sysfs_empty"
        block_dir.mkdir()

        code, out = self.run_scan(sysfs_block=block_dir, mounts_path=mounts_file)
        self.assertEqual(code, 0)
        # Pseudo filesystems sysfs/proc/tmpfs are ignored, leaving / and /boot/efi
        self.assertEqual(len(out["mounts"]), 2)
        devs = [m["device"] for m in out["mounts"]]
        self.assertIn("/dev/sda2", devs)
        self.assertIn("/dev/sda1", devs)

    def test_missing_sysfs_reports_error(self):
        missing = self.root / "missing_block"
        code, out = self.run_scan(sysfs_block=missing)
        self.assertEqual(code, 1)
        self.assertTrue(out["errors"])
        self.assertEqual(out["status"], "unreadable")

    def test_host_storage_detection(self):
        # Scan without explicit parameters uses host fallback
        code, out = self.run_scan()
        self.assertEqual(code, 0)
        self.assertEqual(out["status"], "detected")
        self.assertGreater(len(out["disks"]), 0)
        capacities = [disk["total_bytes"] for disk in out["disks"]]
        self.assertTrue(all(size >= 0 for size in capacities))
        self.assertTrue(any(size > 0 for size in capacities))


if __name__ == "__main__":
    unittest.main()

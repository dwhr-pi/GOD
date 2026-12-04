import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "mini-god" / "source" / "memory-detect" / "memory_detect.py"
)


class MemoryDetectTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmpdir.cleanup)
        self.root = Path(self.tmpdir.name)

    def run_scan(self, meminfo_path=None, sysfs_node=None, sysfs_dmi=None):
        cmd = [sys.executable, str(SCRIPT)]
        if meminfo_path is not None:
            cmd.extend(["--meminfo", str(meminfo_path)])
        if sysfs_node is not None:
            cmd.extend(["--sysfs-node", str(sysfs_node)])
        if sysfs_dmi is not None:
            cmd.extend(["--sysfs-dmi", str(sysfs_dmi)])

        res = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        return res.returncode, json.loads(res.stdout)

    def test_standard_desktop_meminfo(self):
        meminfo = self.root / "meminfo_desktop"
        meminfo.write_text(
            "MemTotal:       16281788 kB\n"
            "MemFree:         4123456 kB\n"
            "MemAvailable:   12345678 kB\n"
            "Buffers:          234567 kB\n"
            "Cached:          8765432 kB\n"
            "SwapTotal:       8388608 kB\n"
            "SwapFree:        8388608 kB\n",
            encoding="utf-8"
        )
        code, out = self.run_scan(meminfo_path=meminfo)
        self.assertEqual(code, 0)
        self.assertEqual(out["status"], "detected")
        self.assertEqual(out["ram_total_bytes"], 16281788 * 1024)
        self.assertAlmostEqual(out["ram_total_gib"], 15.53, places=1)
        self.assertEqual(out["ram_available_bytes"], 12345678 * 1024)
        self.assertEqual(out["swap_total_bytes"], 8388608 * 1024)
        self.assertEqual(out["swap_free_bytes"], 8388608 * 1024)

    def test_embedded_low_resource_meminfo(self):
        meminfo = self.root / "meminfo_sbc"
        meminfo.write_text(
            "MemTotal:         524288 kB\n"
            "MemFree:           45120 kB\n"
            "MemAvailable:     120500 kB\n"
            "Buffers:            5120 kB\n"
            "Cached:            80200 kB\n"
            "SwapTotal:             0 kB\n"
            "SwapFree:              0 kB\n",
            encoding="utf-8"
        )
        code, out = self.run_scan(meminfo_path=meminfo)
        self.assertEqual(code, 0)
        self.assertEqual(out["status"], "detected")
        self.assertEqual(out["ram_total_bytes"], 524288 * 1024)
        self.assertEqual(out["ram_total_gib"], 0.5)
        self.assertEqual(out["swap_total_bytes"], 0)

    def test_numa_nodes_topology(self):
        meminfo = self.root / "meminfo_numa"
        meminfo.write_text(
            "MemTotal:       67108864 kB\n"
            "MemFree:        33554432 kB\n"
            "MemAvailable:   33554432 kB\n",
            encoding="utf-8"
        )
        node_dir = self.root / "sysfs_node"
        node_dir.mkdir()
        for idx in range(2):
            nd = node_dir / f"node{idx}"
            nd.mkdir()
            (nd / "meminfo").write_text(
                f"Node {idx} MemTotal:       33554432 kB\n"
                f"Node {idx} MemFree:        16777216 kB\n",
                encoding="utf-8"
            )

        code, out = self.run_scan(meminfo_path=meminfo, sysfs_node=node_dir)
        self.assertEqual(code, 0)
        self.assertEqual(out["numa_nodes"], 2)
        self.assertEqual(len(out["numa_memory"]), 2)
        self.assertEqual(out["numa_memory"][0]["node_id"], 0)
        self.assertEqual(out["numa_memory"][0]["ram_total_bytes"], 33554432 * 1024)

    def test_missing_meminfo_reports_error(self):
        missing = self.root / "missing_meminfo"
        code, out = self.run_scan(meminfo_path=missing)
        self.assertEqual(code, 1)
        self.assertTrue(out["errors"])
        self.assertEqual(out["status"], "unreadable")

    def test_host_memory_detection(self):
        # Scan without explicit parameters uses host fallback
        code, out = self.run_scan()
        self.assertEqual(code, 0)
        self.assertEqual(out["status"], "detected")
        self.assertGreater(out["ram_total_bytes"], 0)
        self.assertGreater(out["ram_total_gib"], 0.0)


if __name__ == "__main__":
    unittest.main()

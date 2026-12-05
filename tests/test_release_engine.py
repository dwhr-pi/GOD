import hashlib
import json
import tarfile
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "release" / "release_engine.py"
import sys
sys.path.insert(0, str(SCRIPT.parent))
import release_engine as re


class ReleaseEngineTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmpdir.cleanup)
        self.root = Path(self.tmpdir.name)

        self.out_dir = self.root / "releases"
        self.engine = re.ReleaseEngine(output_dir=self.out_dir, repo_root=self.root)

    def test_calculate_sha256(self):
        sample = self.root / "sample.bin"
        sample.write_bytes(b"DETERMINISTIC_RELEASE_BYTES")
        expected_sha = hashlib.sha256(b"DETERMINISTIC_RELEASE_BYTES").hexdigest()

        calc = self.engine.calculate_sha256(sample)
        self.assertEqual(calc, expected_sha)

    def test_plan_iso_layout_x86_desktop(self):
        layout = self.engine.plan_iso_layout("x86_64", "full_desktop", "0.1.0-alpha")
        self.assertEqual(layout["architecture"], "x86_64")
        self.assertEqual(layout["edition"], "full_desktop")
        self.assertEqual(layout["version"], "0.1.0-alpha")
        self.assertEqual(layout["codename"], "Alpha – Apollo")
        self.assertIn("/boot/grub", layout["directories"])
        self.assertIn("/EFI/BOOT", layout["directories"])
        self.assertIn("desktop-organizer", layout["payload_components"])
        self.assertIn("wine-manager", layout["payload_components"])
        self.assertIn("retro-manager", layout["payload_components"])

    def test_plan_iso_layout_aarch64_server(self):
        layout = self.engine.plan_iso_layout("aarch64", "headless_server", "0.1.0-alpha")
        self.assertEqual(layout["architecture"], "aarch64")
        self.assertEqual(layout["edition"], "headless_server")
        self.assertIn("server-manager", layout["payload_components"])
        self.assertIn("podman-runtime", layout["payload_components"])
        self.assertIn("bootaa64.efi", layout["boot_artifacts"]["uefi_esp_image"])

    def test_unsupported_arch_or_edition_raises_error(self):
        with self.assertRaises(re.ReleaseEngineeringError):
            self.engine.plan_iso_layout("mips", "full_desktop")

        with self.assertRaises(re.ReleaseEngineeringError):
            self.engine.plan_iso_layout("x86_64", "unsupported_edition")

    def test_generate_xorriso_command(self):
        plan = self.engine.plan_iso_layout("x86_64", "full_desktop")
        res = self.engine.generate_xorriso_command(plan, staging_dir="/tmp/staging", output_iso_path="/tmp/test.iso")

        self.assertIn("xorriso", res["command_args"])
        self.assertIn("-isohybrid-gpt-basdat", res["command_args"])
        self.assertIn("--modification-date=", res["command_string"])
        self.assertIn("EFI/BOOT/efiboot.img", res["command_string"])

    def test_assemble_reproducible_tarball(self):
        res = self.engine.assemble_release_tarball("0.1.0-alpha", "x86_64")
        tar_path = Path(res["tarball_path"])
        self.assertTrue(tar_path.is_file())
        self.assertGreater(res["size_bytes"], 100)
        self.assertEqual(len(res["sha256"]), 64)

        # Verify normalized tar metadata
        with tarfile.open(tar_path, "r:gz") as tar:
            for member in tar.getmembers():
                self.assertEqual(member.mtime, re.REPRODUCIBLE_EPOCH)
                self.assertEqual(member.uid, 0)
                self.assertEqual(member.gid, 0)
                self.assertEqual(member.uname, "root")
                self.assertEqual(member.gname, "root")

    def test_generate_sha256sums_manifest(self):
        # Create test files
        f1 = self.out_dir / "god-release-1.iso"
        f1.write_bytes(b"ISO_DATA_1")
        f2 = self.out_dir / "god-release-2.iso"
        f2.write_bytes(b"ISO_DATA_2")

        res = self.engine.generate_sha256sums_manifest([f1, f2])
        manifest_file = Path(res["manifest_file"])
        self.assertTrue(manifest_file.is_file())

        content = manifest_file.read_text(encoding="utf-8")
        self.assertIn("god-release-1.iso", content)
        self.assertIn("god-release-2.iso", content)

    def test_generate_release_metadata(self):
        res = self.engine.generate_release_metadata("0.1.0-alpha")
        meta_file = Path(res["metadata_file"])
        self.assertTrue(meta_file.is_file())

        meta = res["metadata"]
        self.assertEqual(meta["release_version"], "0.1.0-alpha")
        self.assertEqual(meta["codename"], "Alpha – Apollo")
        self.assertEqual(meta["standards_compliance"]["posix"], "IEEE 1003.1-2024")
        self.assertEqual(meta["standards_compliance"]["spdx"], "SPDX-2.3")
        self.assertIn("pure_assembler_edition", meta["long_term_goals"])


if __name__ == "__main__":
    unittest.main()

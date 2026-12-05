import json
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path


SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "mini-god" / "build_engine.py"
)


class BuildEngineTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmpdir.cleanup)
        self.root = Path(self.tmpdir.name)

        # Import build_engine module dynamically
        sys.path.insert(0, str(SCRIPT.parent))
        import build_engine
        self.be = build_engine

    def test_verify_checksums_pass(self):
        # Verify the actual repository offline-repo
        ok, errors = self.be.verify_checksums()
        self.assertTrue(ok)
        self.assertEqual(len(errors), 0)

    def test_verify_checksums_corrupted_fails(self):
        mock_offline = self.root / "offline"
        mock_offline.mkdir()

        # Create 8 dummy archives
        for mod, _ in self.be.MODULES:
            (mock_offline / f"{mod}.tar.gz").write_bytes(b"good-content")

        # Create valid sums
        sums_file = mock_offline / "sha256sums.txt"
        h = self.be.compute_sha256(mock_offline / "cpu-detect.tar.gz")
        lines = [f"{h}  {mod}.tar.gz" for mod, _ in self.be.MODULES]
        sums_file.write_text("\n".join(lines) + "\n", encoding="utf-8")

        # Corrupt one archive
        (mock_offline / "gpu-detect.tar.gz").write_bytes(b"corrupted-content")

        ok, errors = self.be.verify_checksums(mock_offline, sums_file)
        self.assertFalse(ok)
        self.assertTrue(any("gpu-detect.tar.gz" in err for err in errors))

    def test_build_runtime_and_sbom(self):
        dist_dir = self.root / "dist"
        artifacts = self.be.build_runtime_bundle(dist_dir=dist_dir)

        # 1. Runtime directory check
        runtime_dir = artifacts["runtime_dir"]
        self.assertTrue(runtime_dir.is_dir())
        runner = runtime_dir / "mini_god_runner.py"
        self.assertTrue(runner.is_file())

        # Check all 8 modules are unpacked
        modules_dir = runtime_dir / "modules"
        for mod, script in self.be.MODULES:
            self.assertTrue((modules_dir / mod / script).is_file(), f"Missing unpacked {mod}/{script}")

        # 2. Bundle archive check
        bundle_tar = artifacts["bundle_tar"]
        self.assertTrue(bundle_tar.is_file())
        with tarfile.open(bundle_tar, "r:gz") as tar:
            names = tar.getnames()
            self.assertTrue(any("mini_god_runner.py" in n for n in names))

        # 3. SBOM check
        sbom_path = artifacts["sbom_path"]
        self.assertTrue(sbom_path.is_file())
        sbom = json.loads(sbom_path.read_text(encoding="utf-8"))
        self.assertEqual(sbom["spdxVersion"], "SPDX-2.3")
        self.assertEqual(len(sbom["packages"]), 8)
        self.assertTrue(all(p["licenseConcluded"] == "GPL-3.0-only" for p in sbom["packages"]))


if __name__ == "__main__":
    unittest.main()

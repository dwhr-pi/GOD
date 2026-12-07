from email.utils import format_datetime
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest

from modules.apt_staging import stage_packages, StagingError


PLAN = {
    "schema_version": 1, "status": "PLANNED", "blockers": [],
    "target": {"distribution": "debian", "architecture": "x86_64"},
    "packages": {"manager": "apt", "required": ["god-test-core"]},
}


@unittest.skipUnless(os.name == "posix" and all(shutil.which(x) for x in ("apt-get", "gpg", "gpgv")),
                     "requires Linux APT and GnuPG")
class AptStagingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = TemporaryDirectory(prefix="god-apt-test-")
        cls.addClassCleanup(temp.cleanup)
        cls.root = Path(temp.name)
        cls.gnupg = cls.root / "gnupg"
        cls.gnupg.mkdir(mode=0o700)
        cls.keyring = cls.root / "archive.gpg"
        cls.gpg("--pinentry-mode", "loopback", "--passphrase", "",
                "--quick-generate-key", "GOD staging fixture", "ed25519", "sign", "1d")
        cls.gpg("--output", str(cls.keyring), "--export")

    @classmethod
    def gpg(cls, *args):
        subprocess.run(["gpg", "--homedir", str(cls.gnupg), "--batch", "--yes", *args],
                       capture_output=True, check=True, timeout=20)

    def setUp(self):
        work = TemporaryDirectory(dir=self.root)
        self.addCleanup(work.cleanup)
        self.mirror = Path(work.name)
        self.release_dir = self.mirror / "dists/godtest"
        self.index = self.release_dir / "main/binary-amd64/Packages"
        self.index.parent.mkdir(parents=True)
        for name, arch, dependencies in (
            ("god-test-core", "amd64", "Depends: god-test-leaf\n"),
            ("god-test-leaf", "all", ""),
        ):
            with self.index.open("a", encoding="ascii") as index:
                index.write(
                    f"Package: {name}\nVersion: 1.0\nArchitecture: {arch}\n{dependencies}"
                    f"Filename: pool/{name}.deb\nSize: 1\nSHA256: {'0' * 64}\n"
                    "Description: Synthetic APT index entry\n\n"
                )

    def sign(self, origin="Debian"):
        now = datetime.now(timezone.utc)
        data = self.index.read_bytes()
        release = self.release_dir / "Release"
        release.write_text(
            f"Origin: {origin}\nLabel: GOD fixture\nSuite: godtest\nCodename: godtest\n"
            f"Date: {format_datetime(now, usegmt=True)}\n"
            f"Valid-Until: {format_datetime(now + timedelta(days=1), usegmt=True)}\n"
            "Architectures: amd64\nComponents: main\nSHA256:\n"
            f" {sha256(data).hexdigest()} {len(data)} main/binary-amd64/Packages\n",
            encoding="ascii",
        )
        self.gpg("--output", str(self.release_dir / "InRelease"), "--clearsign", str(release))

    def test_signed_mirror_resolves_transitive_package_without_writes_to_mirror(self):
        self.sign()
        before = {p: p.read_bytes() for p in self.mirror.rglob("*") if p.is_file()}
        report = stage_packages(PLAN, self.mirror, self.keyring, "godtest")
        self.assertEqual(report["status"], "STAGED")
        self.assertEqual(report["mode"], "simulation")
        self.assertEqual({(p["package"], p["version"], p["architecture"]) for p in report["packages"]},
                         {("god-test-core", "1.0", "amd64"), ("god-test-leaf", "1.0", "all")})
        self.assertEqual(before, {p: p.read_bytes() for p in self.mirror.rglob("*") if p.is_file()})

    def test_authenticated_index_of_wrong_distribution_is_blocked(self):
        self.sign("Ubuntu")
        with self.assertRaisesRegex(StagingError, "target origin"):
            stage_packages(PLAN, self.mirror, self.keyring, "godtest")

    def test_tampered_index_is_blocked(self):
        self.sign()
        self.index.write_bytes(self.index.read_bytes().replace(b"Version: 1.0", b"Version: 2.0"))
        with self.assertRaisesRegex(StagingError, "Hash Sum mismatch"):
            stage_packages(PLAN, self.mirror, self.keyring, "godtest")

    def test_unsigned_mirror_is_blocked(self):
        self.sign()
        (self.release_dir / "InRelease").unlink()
        with self.assertRaisesRegex(StagingError, "not signed"):
            stage_packages(PLAN, self.mirror, self.keyring, "godtest")


class AptStagingValidationTests(unittest.TestCase):
    def test_package_version_and_action_syntax_cannot_be_injected(self):
        for package in ("god-test-core-", "pkg=1", "--assume-yes"):
            with self.subTest(package=package):
                plan = {**PLAN, "packages": {"manager": "apt", "required": [package]}}
                with self.assertRaisesRegex(StagingError, "package names"):
                    stage_packages(plan, Path("."), Path("missing.gpg"), "godtest")

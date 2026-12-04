import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "mini-god" / "source" / "os-detect" / "os_detect.py"
)


class OsDetectTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmpdir.cleanup)
        self.root = Path(self.tmpdir.name)

    def run_scan(self, os_release=None, proc_version=None, dietpi_version=None, run_systemd=None):
        cmd = [sys.executable, str(SCRIPT)]
        if os_release is not None:
            cmd.extend(["--os-release", str(os_release)])
        if proc_version is not None:
            cmd.extend(["--proc-version", str(proc_version)])
        if dietpi_version is not None:
            cmd.extend(["--dietpi-version", str(dietpi_version)])
        if run_systemd is not None:
            cmd.extend(["--run-systemd", str(run_systemd)])

        res = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        return res.returncode, json.loads(res.stdout)

    def test_dietpi_fixture(self):
        os_release = self.root / "os-release-dietpi"
        os_release.write_text(
            'PRETTY_NAME="Debian GNU/Linux 12 (bookworm)"\n'
            'NAME="Debian GNU/Linux"\n'
            'VERSION_ID="12"\n'
            'VERSION="12 (bookworm)"\n'
            'VERSION_CODENAME=bookworm\n'
            'ID=debian\n'
            'HOME_URL="https://www.debian.org/"\n',
            encoding="utf-8"
        )
        dietpi_ver = self.root / "dietpi_version"
        dietpi_ver.write_text(
            "G_DIETPI_VERSION_CORE=9\n"
            "G_DIETPI_VERSION_SUB=8\n"
            "G_DIETPI_VERSION_RC=0\n"
            "G_GITBRANCH='master'\n",
            encoding="utf-8"
        )
        proc_ver = self.root / "proc_version_dietpi"
        proc_ver.write_text(
            "Linux version 6.6.20+rpt-rpi-v8 (steve@raspberrypi) (gcc-12) #1 SMP PREEMPT\n",
            encoding="utf-8"
        )

        code, out = self.run_scan(os_release=os_release, proc_version=proc_ver, dietpi_version=dietpi_ver)
        self.assertEqual(code, 0)
        self.assertEqual(out["status"], "detected")
        self.assertEqual(out["distribution"], "dietpi")
        self.assertEqual(out["compatibility_profile"], "dietpi")
        self.assertEqual(out["distribution_version"], "9.8.0")
        self.assertEqual(out["kernel_version"], "6.6.20+rpt-rpi-v8")

    def test_debian_stable_fixture(self):
        os_release = self.root / "os-release-debian"
        os_release.write_text(
            'PRETTY_NAME="Debian GNU/Linux 12 (bookworm)"\n'
            'NAME="Debian GNU/Linux"\n'
            'VERSION_ID="12"\n'
            'VERSION="12 (bookworm)"\n'
            'VERSION_CODENAME=bookworm\n'
            'ID=debian\n',
            encoding="utf-8"
        )
        systemd_dir = self.root / "systemd_flag"
        systemd_dir.mkdir()

        code, out = self.run_scan(os_release=os_release, run_systemd=systemd_dir)
        self.assertEqual(code, 0)
        self.assertEqual(out["status"], "detected")
        self.assertEqual(out["distribution"], "debian")
        self.assertEqual(out["compatibility_profile"], "debian")
        self.assertEqual(out["codename"], "bookworm")
        self.assertEqual(out["init_system"], "systemd")

    def test_ubuntu_lts_fixture(self):
        os_release = self.root / "os-release-ubuntu"
        os_release.write_text(
            'NAME="Ubuntu"\n'
            'VERSION="22.04.4 LTS (Jammy Jellyfish)"\n'
            'ID=ubuntu\n'
            'ID_LIKE=debian\n'
            'PRETTY_NAME="Ubuntu 22.04.4 LTS"\n'
            'VERSION_ID="22.04"\n'
            'VERSION_CODENAME=jammy\n',
            encoding="utf-8"
        )
        proc_ver = self.root / "proc_version_ubuntu"
        proc_ver.write_text(
            "Linux version 5.15.0-105-generic (buildd@lcy02-amd64-071) (gcc-11) #115-Ubuntu SMP\n",
            encoding="utf-8"
        )

        code, out = self.run_scan(os_release=os_release, proc_version=proc_ver)
        self.assertEqual(code, 0)
        self.assertEqual(out["status"], "detected")
        self.assertEqual(out["distribution"], "ubuntu")
        self.assertEqual(out["compatibility_profile"], "ubuntu")
        self.assertEqual(out["distribution_version"], "22.04")
        self.assertEqual(out["kernel_version"], "5.15.0-105-generic")

    def test_missing_os_release_reports_error(self):
        missing = self.root / "does_not_exist"
        code, out = self.run_scan(os_release=missing)
        self.assertEqual(code, 1)
        self.assertTrue(out["errors"])
        self.assertEqual(out["status"], "unreadable")

    def test_host_os_detection(self):
        # Scan without explicit parameters uses host fallback
        code, out = self.run_scan()
        self.assertEqual(code, 0)
        self.assertEqual(out["status"], "detected")
        self.assertIn(out["os_family"], ("windows", "linux", "darwin"))
        self.assertNotEqual(out["pretty_name"], "unknown")


if __name__ == "__main__":
    unittest.main()

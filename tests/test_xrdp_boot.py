import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "server/systemd/enable-xrdp-boot.sh"
SERVICE = (
    "[Unit]\nDescription=Test service\n"
    "[Service]\nExecStart=/bin/true\n"
    "[Install]\nWantedBy=multi-user.target\n"
)


@unittest.skipUnless(shutil.which("systemctl") and shutil.which("sh"), "requires systemd tools")
class XrdpBootTests(unittest.TestCase):
    def run_command(self, *args, succeeds=True):
        result = subprocess.run(args, capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode == 0, succeeds, result.stdout + result.stderr)
        return result.stdout.strip()

    def test_persistent_target_survives_vendor_replacement_and_respects_masks(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            units = root / "usr/lib/systemd/system"
            units.mkdir(parents=True)
            (units / "multi-user.target").write_text("[Unit]\nDescription=Test boot target\n")
            for service in ("xrdp", "xrdp-sesman"):
                (units / f"{service}.service").write_text(SERVICE)

            self.run_command("sh", str(SCRIPT), work)
            self.run_command("sh", str(SCRIPT), work)
            target = root / "etc/systemd/system/multi-user.target.wants/god-xrdp.target"
            self.assertTrue(target.is_symlink())
            installed = root / "etc/systemd/system/god-xrdp.target"
            self.assertIn("Wants=xrdp.service xrdp-sesman.service\n", installed.read_text())

            (units / "xrdp.service").unlink()
            (units / "xrdp.service").write_text(SERVICE + "# replacement package\n")
            systemctl = ("systemctl", f"--root={work}")
            self.assertEqual(self.run_command(*systemctl, "is-enabled", "god-xrdp.target"), "enabled")
            self.assertEqual(self.run_command(*systemctl, "is-enabled", "xrdp.service", succeeds=False), "disabled")

            self.run_command(*systemctl, "mask", "xrdp.service")
            self.run_command("sh", str(SCRIPT), work, succeeds=False)
            self.assertEqual(self.run_command(*systemctl, "is-enabled", "xrdp.service", succeeds=False), "masked")

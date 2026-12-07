import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from modules.feature_planner import CATALOG, plan_features


class FeaturePlannerTests(unittest.TestCase):
    def setUp(self):
        self.catalog = json.loads(CATALOG.read_text(encoding="utf-8"))

    def test_headless_resolves_explicit_ssh_once(self):
        baseline = copy.deepcopy(self.catalog)
        result = plan_features(
            self.catalog, "headless", "debian", "amd64", ["SSH-Server", "SSH-Server"],
        )
        self.assertEqual(self.catalog, baseline)
        self.assertEqual(result["status"], "PLANNED")
        self.assertEqual(result["target"]["architecture"], "x86_64")
        ids = [row["id"] for row in result["features"]]
        self.assertEqual(ids.count("SSH-Server"), 1)
        self.assertLess(ids.index("Server-Manager"), ids.index("SSH-Server"))
        self.assertEqual(result["packages"]["required"], ["openssh-server", "python3"])
        self.assertEqual(result["packages"]["availability"], "unverified")

    def test_core_does_not_add_network_service(self):
        result = plan_features(self.catalog, "minimal-core", "dietpi", "arm64", offline_packages=["python3"])
        self.assertEqual(result["status"], "PLANNED")
        self.assertEqual(result["target"]["architecture"], "aarch64")
        self.assertEqual(result["packages"]["availability"], "inventory_only")
        self.assertEqual(result["packages"]["required"], ["python3"])
        self.assertNotIn("Server-Manager", [row["id"] for row in result["features"]])

    def test_missing_and_cyclic_dependencies_and_declared_conflict(self):
        features = self.catalog["features"]
        features["Module-Manager"]["dependencies"] = ["Module-Manager"]
        features["Recovery-Engine"]["dependencies"] = ["Unknown"]
        features["OS-detect"]["conflicts"] = ["Server-Manager"]
        result = plan_features(self.catalog, "headless", "ubuntu", "x86_64")
        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(len(result["blockers"]), 3)
        self.assertIn("Circular dependency", result["blockers"][0])
        self.assertIn("Unknown", result["blockers"][1])
        self.assertIn("Conflicting features", result["blockers"][2])

    def test_rejects_unknown_target_and_missing_offline_packages(self):
        result = plan_features(
            self.catalog, "headless", "unknown", "riscv64", ["SSH-Server"], ["python3"],
        )
        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(len(result["blockers"]), 3)
        self.assertIsNone(result["packages"]["manager"])
        self.assertIn("openssh-server", result["blockers"][-1])

    def test_cli_offline_inventory_is_read_only(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as work:
            inventory = Path(work) / "inventory.json"
            inventory.write_bytes(b'["python3"]')
            cmd = [
                sys.executable, "-B", "-m", "modules.feature_planner", "headless",
                "--distribution", "debian", "--architecture", "amd64",
                "--feature", "SSH-Server", "--offline-inventory", str(inventory),
            ]
            result = subprocess.run(cmd, cwd=root, capture_output=True, text=True, timeout=10)
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertEqual(json.loads(result.stdout)["status"], "BLOCKED")
            self.assertEqual(inventory.read_bytes(), b'["python3"]')
            self.assertEqual(list(Path(work).iterdir()), [inventory])

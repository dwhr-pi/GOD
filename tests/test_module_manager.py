import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "modules" / "module_manager.py"
import sys
sys.path.insert(0, str(SCRIPT.parent))
import module_manager as mm


class ModuleManagerTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmpdir.cleanup)
        self.root = Path(self.tmpdir.name)

        self.reg_file = self.root / "registry.json"
        self.install_root = self.root / "modules"
        self.mgr = mm.ModuleManager(registry_file=self.reg_file, install_root=self.install_root)

    def create_mock_metadata(self, mod_id, dependencies=None):
        return {
            "MODULE-ID": mod_id,
            "VERSION": "1.0.0",
            "DESCRIPTION": f"Mock component {mod_id}",
            "LICENSE": "GPL-3.0",
            "SOURCECODE": "src/test.py",
            "DEPENDENCIES": dependencies or [],
            "ARCHITECTURE": "cross-platform",
            "HARDWARE_REQUIREMENTS": "None",
            "OS_REQUIREMENTS": "Linux, POSIX, Windows",
            "INSTALL_LOGIC": "Copy files",
            "DEINSTALL_LOGIC": "Remove files",
            "UPDATE_LOGIC": "Overwrite",
            "TESTS": "Unit tests PASS",
            "SECURITY_INFO": "Safe module",
        }

    def test_metadata_validation_missing_field(self):
        broken = {"MODULE-ID": "test", "VERSION": "1.0.0"}
        with self.assertRaises(mm.ModuleManagerError):
            mm.parse_module_metadata(broken)

    def test_dependency_resolution_order(self):
        # A depends on B, B depends on C
        self.mgr.register_module(self.create_mock_metadata("C"))
        self.mgr.register_module(self.create_mock_metadata("B", dependencies=["C"]))
        self.mgr.register_module(self.create_mock_metadata("A", dependencies=["B"]))

        order = self.mgr.resolve_dependencies("A")
        self.assertEqual(order, ["C", "B", "A"])

    def test_circular_dependency_detected(self):
        # X depends on Y, Y depends on X
        self.mgr.register_module(self.create_mock_metadata("X", dependencies=["Y"]))
        self.mgr.register_module(self.create_mock_metadata("Y", dependencies=["X"]))

        with self.assertRaises(mm.DependencyError):
            self.mgr.resolve_dependencies("X")

    def test_state_transitions_lifecycle(self):
        meta = self.create_mock_metadata("core-service")
        self.mgr.register_module(meta, state="AVAILABLE")
        self.assertEqual(self.mgr.registry["core-service"]["state"], "AVAILABLE")

        # 1. Install
        installed = self.mgr.install_module("core-service")
        self.assertIn("core-service", installed)
        self.assertEqual(self.mgr.registry["core-service"]["state"], "INSTALLED")
        self.assertTrue((self.install_root / "core-service" / "godmodule.json").is_file())

        # 2. Enable
        self.mgr.enable_module("core-service")
        self.assertEqual(self.mgr.registry["core-service"]["state"], "ENABLED")

        # 3. Disable
        self.mgr.disable_module("core-service")
        self.assertEqual(self.mgr.registry["core-service"]["state"], "DISABLED")

        # 4. Uninstall
        self.mgr.uninstall_module("core-service")
        self.assertEqual(self.mgr.registry["core-service"]["state"], "AVAILABLE")
        self.assertFalse((self.install_root / "core-service").exists())

    def test_disable_blocked_if_depended_upon(self):
        self.mgr.register_module(self.create_mock_metadata("base"))
        self.mgr.register_module(self.create_mock_metadata("app", dependencies=["base"]))

        self.mgr.install_module("app")
        self.mgr.enable_module("base")
        self.mgr.enable_module("app")

        # Trying to disable 'base' while 'app' is ENABLED must fail
        with self.assertRaises(mm.DependencyError):
            self.mgr.disable_module("base")


if __name__ == "__main__":
    unittest.main()

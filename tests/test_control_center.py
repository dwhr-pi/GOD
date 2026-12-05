import json
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "control-center" / "control_center.py"
import sys
sys.path.insert(0, str(SCRIPT.parent))
sys.path.insert(0, str(SCRIPT.parents[1] / "appearance"))
sys.path.insert(0, str(SCRIPT.parents[1] / "modules"))
sys.path.insert(0, str(SCRIPT.parents[1] / "appstore"))

import control_center as cc
import appearance_engine as ape
import module_manager as mm
import appstore_engine as ae


class ControlCenterEngineTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmpdir.cleanup)
        self.root = Path(self.tmpdir.name)

        # 1. Appearance setup
        self.themes_dir = self.root / "themes"
        self.state_file = self.root / "active_theme.json"
        sig_src = Path(__file__).resolve().parents[1] / "appearance" / "themes" / "black-gold-universe"
        import shutil
        shutil.copytree(sig_src, self.themes_dir / "black-gold-universe")
        self.app_eng = ape.AppearanceEngine(themes_dir=self.themes_dir, state_file=self.state_file)

        # 2. ModuleManager setup
        self.mod_reg = self.root / "mod_reg.json"
        self.mod_install = self.root / "mod_install"
        self.mod_mgr = mm.ModuleManager(registry_file=self.mod_reg, install_root=self.mod_install)

        # Register a sample module
        self.mod_mgr.register_module({
            "MODULE-ID": "sample-mod",
            "VERSION": "1.0.0",
            "DESCRIPTION": "Sample test module",
            "LICENSE": "GPL-3.0",
            "SOURCECODE": "test.py",
            "DEPENDENCIES": [],
            "ARCHITECTURE": "cross-platform",
            "HARDWARE_REQUIREMENTS": "None",
            "OS_REQUIREMENTS": "All",
            "INSTALL_LOGIC": "Copy",
            "DEINSTALL_LOGIC": "Delete",
            "UPDATE_LOGIC": "Overwrite",
            "TESTS": "None",
            "SECURITY_INFO": "Safe",
        })

        # 3. AppStore setup
        self.catalog = self.root / "catalog.json"
        self.installed_db = self.root / "installed.json"
        self.appstore_eng = ae.AppStoreEngine(
            catalog_file=self.catalog,
            installed_db=self.installed_db,
            module_mgr=self.mod_mgr,
        )

        # 4. Hardware profile mock
        self.hw_file = self.root / "mock_hw.json"
        self.hw_file.write_text(json.dumps({
            "cpu": {"model": "Mock AMD Ryzen 9", "cores_logical": 16},
            "memory": {"ram_gib": 32.0},
            "storage": [{"name": "/dev/nvme0n1", "total_gib": 1000.0}],
        }), encoding="utf-8")

        self.engine = cc.ControlCenterEngine(
            appearance_eng=self.app_eng,
            module_mgr=self.mod_mgr,
            appstore_eng=self.appstore_eng,
            hardware_profile_path=self.hw_file,
        )

    def test_overview_aggregates_all_domains(self):
        ov = self.engine.get_system_overview()
        self.assertIn("system", ov)
        self.assertIn("appearance", ov)
        self.assertIn("modules", ov)
        self.assertIn("appstore", ov)
        self.assertIn("hardware", ov)

        self.assertEqual(ov["appearance"]["theme_id"], "god-black-gold-universe")
        self.assertEqual(ov["modules"]["total_registered"], 1)
        self.assertEqual(ov["hardware"]["cpu"], "Mock AMD Ryzen 9")
        self.assertEqual(ov["hardware"]["memory_gib"], 32.0)

    def test_appearance_control_center_color_modification(self):
        res = self.engine.set_theme_color("accent", "#FFAA00")
        self.assertEqual(res["accent"], "#FFAA00")

        # Verify reflected in system overview
        ov = self.engine.get_system_overview()
        self.assertEqual(ov["appearance"]["colors"]["accent"], "#FFAA00")

    def test_module_lifecycle_delegation(self):
        # Install
        inst = self.engine.install_system_module("sample-mod")
        self.assertIn("sample-mod", inst)
        self.assertEqual(self.mod_mgr.registry["sample-mod"]["state"], "INSTALLED")

        # Enable
        self.engine.enable_system_module("sample-mod")
        self.assertEqual(self.mod_mgr.registry["sample-mod"]["state"], "ENABLED")

        # Disable
        self.engine.disable_system_module("sample-mod")
        self.assertEqual(self.mod_mgr.registry["sample-mod"]["state"], "DISABLED")

    def test_appstore_software_delegation(self):
        # Search
        res = self.engine.search_software("htop")
        self.assertGreaterEqual(len(res), 1)

        # Install
        installed = self.engine.install_software("app.terminal.htop", source="apt")
        self.assertEqual(installed["name"], "htop Interactive Process Viewer")
        self.assertEqual(installed["source"], "apt")

    def test_hardware_summary_parsing(self):
        hw = self.engine.get_hardware_summary()
        self.assertEqual(hw["cpu"]["cores_logical"], 16)
        self.assertEqual(hw["memory"]["ram_gib"], 32.0)


if __name__ == "__main__":
    unittest.main()

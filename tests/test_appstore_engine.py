import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "appstore" / "appstore_engine.py"
import sys
sys.path.insert(0, str(SCRIPT.parent))
sys.path.insert(0, str(SCRIPT.parents[1] / "modules"))
import appstore_engine as ae
import module_manager as mm


class AppStoreEngineTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmpdir.cleanup)
        self.root = Path(self.tmpdir.name)

        self.catalog_file = self.root / "catalog.json"
        self.installed_db = self.root / "installed.json"
        self.mod_mgr = mm.ModuleManager(
            registry_file=self.root / "mod_reg.json",
            install_root=self.root / "mod_install",
        )
        self.engine = ae.AppStoreEngine(
            catalog_file=self.catalog_file,
            installed_db=self.installed_db,
            module_mgr=self.mod_mgr,
        )

    def test_search_by_query_and_category(self):
        # Search for 'cpu'
        res = self.engine.search(query="cpu")
        self.assertGreaterEqual(len(res), 1)
        self.assertEqual(res[0]["id"], "god.core.cpu-detect")

        # Filter by category
        ai_res = self.engine.search(category="ai")
        self.assertEqual(len(ai_res), 1)
        self.assertEqual(ai_res[0]["id"], "ai.model.deepseek-r1-qwen-7b")

        # Filter by source type
        theme_res = self.engine.search(source_type="theme")
        self.assertEqual(len(theme_res), 1)
        self.assertEqual(theme_res[0]["id"], "god.theme.black-gold-universe")

    def test_get_details_and_security_declarations(self):
        details = self.engine.get_details("god.theme.black-gold-universe")
        self.assertEqual(details["name"], "GOD Signature Theme: Black & Gold Universe")
        self.assertFalse(details["is_installed"])
        self.assertTrue(details["security"]["sandbox"])

    def test_install_and_source_selection(self):
        # Install htop preferring flatpak source
        installed = self.engine.install_package("app.terminal.htop", preferred_source="flatpak")
        self.assertEqual(installed["name"], "htop Interactive Process Viewer")
        self.assertEqual(installed["source"], "flatpak")

        all_inst = self.engine.list_installed()
        self.assertEqual(len(all_inst), 1)
        self.assertEqual(all_inst[0]["id"], "app.terminal.htop")

        # Details must reflect installation
        det = self.engine.get_details("app.terminal.htop")
        self.assertTrue(det["is_installed"])
        self.assertEqual(det["installed_source"], "flatpak")

    def test_check_updates_detection(self):
        # Install older version manually
        self.engine.installed["app.terminal.htop"] = {
            "name": "htop",
            "version": "3.1.0",
            "source": "apt",
            "category": "utilities",
            "installed_at": "2026-01-01T00:00:00Z",
        }
        self.engine._save_installed()

        updates = self.engine.check_updates()
        self.assertEqual(len(updates), 1)
        self.assertEqual(updates[0]["id"], "app.terminal.htop")
        self.assertEqual(updates[0]["current_version"], "3.1.0")
        self.assertEqual(updates[0]["available_version"], "3.2.2")

    def test_uninstall_package(self):
        self.engine.install_package("god.core.cpu-detect")
        self.assertEqual(len(self.engine.list_installed()), 1)

        self.engine.uninstall_package("god.core.cpu-detect")
        self.assertEqual(len(self.engine.list_installed()), 0)

    def test_unknown_package_raises_error(self):
        with self.assertRaises(ae.AppStoreError):
            self.engine.get_details("non.existent.app")


if __name__ == "__main__":
    unittest.main()

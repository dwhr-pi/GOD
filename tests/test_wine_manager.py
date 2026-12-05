import json
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "compatibility" / "windows" / "wine_manager.py"
import sys
sys.path.insert(0, str(SCRIPT.parent))
import wine_manager as wm


class WineManagerTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmpdir.cleanup)
        self.root = Path(self.tmpdir.name)

        self.cfg_file = self.root / "prefixes.json"
        self.storage_root = self.root / "wine_storage"
        self.mgr = wm.WineCompatibilityManager(config_file=self.cfg_file, storage_root=self.storage_root)

    def test_default_prefix_created(self):
        prefs = self.mgr.list_prefixes()
        self.assertGreaterEqual(len(prefs), 1)
        p = prefs[0]
        self.assertEqual(p["id"], "default_win7")
        self.assertEqual(p["windows_version"], "win7")
        self.assertEqual(p["arch"], "win64")

    def test_create_custom_xp_prefix(self):
        res = self.mgr.create_prefix(
            prefix_id="xp_legacy",
            name="Windows XP Legacy Apps",
            windows_version="winxp",
            arch="win32",
            runner="wine-staging",
        )
        self.assertEqual(res["id"], "xp_legacy")
        self.assertEqual(res["windows_version"], "winxp")
        self.assertEqual(res["arch"], "win32")
        self.assertTrue(Path(res["path"]).is_dir())

    def test_duplicate_prefix_raises_error(self):
        with self.assertRaises(wm.CompatibilityError):
            self.mgr.create_prefix("default_win7")

    def test_graphics_and_gaming_configuration(self):
        # Configure DXVK and GameMode
        self.mgr.configure_graphics("default_win7", dxvk=True, vkd3d=False)
        self.mgr.configure_gaming_features("default_win7", gamemode=True, mangohud=True)

        pref = self.mgr.prefixes["default_win7"]
        self.assertTrue(pref["dxvk_enabled"])
        self.assertFalse(pref["vkd3d_enabled"])
        self.assertTrue(pref["gamemode_enabled"])
        self.assertTrue(pref["mangohud_enabled"])

    def test_register_and_launch_app(self):
        # Register game executable
        self.mgr.register_app(
            prefix_id="default_win7",
            app_id="retro_racer",
            name="Retro Racer 2000",
            exe_path="C:\\Games\\Racer\\racer.exe",
            args="-fullscreen",
        )

        launch = self.mgr.generate_launch_command("default_win7", "retro_racer")
        self.assertEqual(launch["prefix_id"], "default_win7")
        self.assertIn("WINEPREFIX", launch["environment_variables"])
        self.assertEqual(launch["environment_variables"]["WINEARCH"], "win64")

        # Gamemode and wine tokens
        cmd_str = launch["full_command_str"]
        self.assertIn("gamemoderun", cmd_str)
        self.assertIn("racer.exe", cmd_str)
        self.assertIn("-fullscreen", cmd_str)

    def test_delete_prefix_cleans_up_files(self):
        p = self.mgr.create_prefix("temp_prefix")
        p_path = Path(p["path"])
        self.assertTrue(p_path.is_dir())

        # Delete
        self.mgr.delete_prefix("temp_prefix")
        self.assertNotIn("temp_prefix", self.mgr.prefixes)
        self.assertFalse(p_path.exists())

    def test_invalid_win_version_raises_error(self):
        with self.assertRaises(wm.CompatibilityError):
            self.mgr.create_prefix("bad_ver", windows_version="win95_unsupported")


if __name__ == "__main__":
    unittest.main()

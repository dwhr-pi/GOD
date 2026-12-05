import json
import tempfile
import unittest
import zipfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "compatibility" / "android" / "waydroid_manager.py"
import sys
sys.path.insert(0, str(SCRIPT.parent))
import waydroid_manager as am


class WaydroidManagerTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmpdir.cleanup)
        self.root = Path(self.tmpdir.name)

        self.cfg_file = self.root / "android_config.json"
        self.storage_root = self.root / "android_storage"
        self.mgr = am.WaydroidManager(config_file=self.cfg_file, storage_root=self.storage_root)

    def test_default_config_and_status(self):
        status = self.mgr.get_status()
        self.assertEqual(status["status"], "INITIALIZED")
        self.assertEqual(status["image_type"], "vanilla")
        self.assertEqual(status["display_mode"], "multi-window")
        self.assertGreaterEqual(status["app_count"], 1)

    def test_configure_container_valid_and_invalid(self):
        # Valid configuration
        res = self.mgr.configure_container(
            image_type="gapps",
            translation_layer="libhoudini",
            display_mode="full-ui",
        )
        self.assertEqual(res["image_type"], "gapps")
        self.assertEqual(res["translation_layer"], "libhoudini")
        self.assertEqual(res["display_mode"], "full-ui")

        # Invalid configuration raises error
        with self.assertRaises(am.AndroidCompatibilityError):
            self.mgr.configure_container(image_type="invalid_os")

        with self.assertRaises(am.AndroidCompatibilityError):
            self.mgr.configure_container(translation_layer="unsupported_layer")

    def test_generate_init_and_session_commands(self):
        self.mgr.configure_container(image_type="gapps")
        init_cmd = self.mgr.generate_init_command()
        self.assertEqual(init_cmd["action"], "init")
        self.assertIn("GAPPS", init_cmd["args"])

        session_start = self.mgr.generate_session_command("start")
        self.assertEqual(session_start["action"], "session_start")
        self.assertIn("session", session_start["args"])
        self.assertIn("start", session_start["args"])
        self.assertIn("WAYLAND_DISPLAY", session_start["environment_variables"])

    def test_inspect_apk_with_arm_library(self):
        # Create a mock APK containing AndroidManifest.xml and ARM native libraries
        apk_path = self.root / "game_sample.apk"
        with zipfile.ZipFile(apk_path, "w") as zf:
            zf.writestr("AndroidManifest.xml", b"MOCK_BINARY_XML")
            zf.writestr("classes.dex", b"DEX_BYTECODE")
            zf.writestr("lib/arm64-v8a/libnative.so", b"ARM64_SO")

        inspection = self.mgr.inspect_apk(apk_path)
        self.assertEqual(inspection["filename"], "game_sample.apk")
        self.assertIn("arm64-v8a", inspection["native_abis"])

        # Check install command generation
        install_cmd = self.mgr.generate_install_command(apk_path)
        self.assertIn("install", install_cmd["args"])
        self.assertIn(str(apk_path.resolve()), install_cmd["command_string"])

    def test_inspect_invalid_apk_raises_error(self):
        invalid_apk = self.root / "corrupted.apk"
        invalid_apk.write_bytes(b"NOT_A_VALID_ZIP")

        with self.assertRaises(am.AndroidCompatibilityError):
            self.mgr.inspect_apk(invalid_apk)

    def test_register_and_launch_app(self):
        self.mgr.register_installed_app(
            package_name="org.fdroid.fdroid",
            app_name="F-Droid",
            activity="org.fdroid.fdroid.views.main.MainActivity",
            categories=["System", "PackageManager"],
        )

        apps = self.mgr.list_apps()
        pkg_names = [a["package_name"] for a in apps]
        self.assertIn("org.fdroid.fdroid", pkg_names)

        launch_cmd = self.mgr.generate_launch_command("org.fdroid.fdroid")
        self.assertEqual(launch_cmd["package_name"], "org.fdroid.fdroid")
        self.assertIn("launch", launch_cmd["args"])
        self.assertIn("org.fdroid.fdroid", launch_cmd["args"])

    def test_export_desktop_shortcut(self):
        res = self.mgr.export_desktop_shortcut("org.lineageos.jelly")
        desktop_path = Path(res["desktop_file"])
        self.assertTrue(desktop_path.is_file())

        content = desktop_path.read_text(encoding="utf-8")
        self.assertIn("[Desktop Entry]", content)
        self.assertIn("waydroid app launch org.lineageos.jelly", content)
        self.assertIn("X-GOD-Subsystem=Android", content)

    def test_uninstall_app_removes_from_catalog(self):
        self.mgr.register_installed_app(
            package_name="com.temporary.test",
            app_name="Temp App",
        )
        self.assertIn("com.temporary.test", [a["package_name"] for a in self.mgr.list_apps()])

        uninstall_cmd = self.mgr.generate_uninstall_command("com.temporary.test")
        self.assertIn("remove", uninstall_cmd["args"])
        self.assertNotIn("com.temporary.test", [a["package_name"] for a in self.mgr.list_apps()])


if __name__ == "__main__":
    unittest.main()

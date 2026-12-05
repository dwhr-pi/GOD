import json
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "livedesktop" / "livedesktop_engine.py"
import sys
sys.path.insert(0, str(SCRIPT.parent))
import livedesktop_engine as lde


class LiveDesktopEngineTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmpdir.cleanup)
        self.root = Path(self.tmpdir.name)

        self.cfg_file = self.root / "state.json"
        self.presets_dir = self.root / "presets"

        # Copy reference preset
        ref_src = Path(__file__).resolve().parents[1] / "livedesktop" / "presets"
        import shutil
        shutil.copytree(ref_src, self.presets_dir)

        self.engine = lde.LiveDesktopEngine(config_file=self.cfg_file, presets_dir=self.presets_dir)

    def test_default_state_and_preset(self):
        state = self.engine.state
        self.assertEqual(state["mode"], "webgl_canvas")
        self.assertEqual(state["active_preset"], "black_gold_universe")
        self.assertTrue(Path(state["preset_path"]).is_file())

    def test_mode_transitions(self):
        self.engine.set_wallpaper_mode("static", custom_path="/tmp/wall.jpg")
        self.assertEqual(self.engine.state["mode"], "static")
        self.assertEqual(self.engine.state["preset_path"], "/tmp/wall.jpg")

        with self.assertRaises(lde.LiveDesktopError):
            self.engine.set_wallpaper_mode("unsupported_mode")

    def test_fullscreen_pause_behavior(self):
        self.engine.set_pause_on_fullscreen(True)
        # Normal state
        self.assertEqual(self.engine.state["resource_management"]["effective_state"], "running")

        # Notify fullscreen app active (e.g. game, video player)
        state_after = self.engine.notify_window_event(has_fullscreen_app=True)
        self.assertEqual(state_after, "paused")
        self.assertEqual(self.engine.state["resource_management"]["effective_state"], "paused")

        # Notify fullscreen app closed
        state_restored = self.engine.notify_window_event(has_fullscreen_app=False)
        self.assertEqual(state_restored, "running")

    def test_eco_mode_throttling(self):
        res = self.engine.set_eco_mode(enabled=True, target_fps=15)
        self.assertTrue(res["eco_mode_enabled"])
        self.assertEqual(res["target_fps"], 15)
        self.assertEqual(res["effective_state"], "eco_throttled_15fps")

    def test_screensaver_security_lock_decoupling(self):
        self.engine.configure_screensaver(enabled=True, lock_on_resume=True)
        unlock_action = self.engine.trigger_screensaver_unlock_sequence()
        # Screensaver must not handle auth itself; hands off to lockscreen PAM
        self.assertEqual(unlock_action["action"], "lockscreen_prompt")
        self.assertEqual(unlock_action["security_status"], "LOCKED")
        self.assertEqual(unlock_action["auth_module"], "pam_system_auth")

    def test_black_gold_universe_html_preset(self):
        preset_file = self.presets_dir / "black_gold_universe.html"
        self.assertTrue(preset_file.is_file())
        html = preset_file.read_text(encoding="utf-8")
        self.assertIn("#050505", html)  # Deep black
        self.assertIn("#D4AF37", html)  # Gold
        self.assertIn("#FF7900", html)  # Accent orange
        self.assertIn("<canvas", html)


if __name__ == "__main__":
    unittest.main()

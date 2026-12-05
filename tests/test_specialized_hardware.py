import json
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "hardware" / "specialized_hardware.py"
import sys
sys.path.insert(0, str(SCRIPT.parent))
import specialized_hardware as sh


class SpecializedHardwareTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmpdir.cleanup)
        self.root = Path(self.tmpdir.name)

        self.cfg_file = self.root / "specialized_hardware.json"
        self.mgr = sh.SpecializedHardwareManager(config_file=self.cfg_file)

    def test_default_3d_display_status(self):
        disp = self.mgr.get_3d_display_status("lg_d2342py")
        self.assertEqual(disp["model"], "LG D2342PY")
        self.assertEqual(disp["active_mode"], "2d_disabled")
        self.assertIn("GSM582A", disp["edid_identifiers"])

    def test_set_3d_mode_row_interleaved(self):
        updated = self.mgr.set_3d_mode("lg_d2342py", mode="row_interleaved", parallax_depth=65, invert_rows=True)
        self.assertEqual(updated["active_mode"], "row_interleaved")
        self.assertEqual(updated["parallax_depth"], 65)
        self.assertTrue(updated["row_interleaved_inversion"])

        # Invalid mode raises error
        with self.assertRaises(sh.HardwareSpecializationError):
            self.mgr.set_3d_mode("lg_d2342py", mode="anaglyph_red_cyan")

    def test_generate_3d_compositor_shader(self):
        self.mgr.set_3d_mode("lg_d2342py", mode="row_interleaved")
        res = self.mgr.generate_3d_compositor_shader("lg_d2342py")
        self.assertEqual(res["mode"], "row_interleaved")
        self.assertIn("row % 2", res["shader_glsl"])
        self.assertIn("leftEyeTexture", res["shader_glsl"])
        self.assertIn("rightEyeTexture", res["shader_glsl"])

    def test_optical_drive_capabilities_and_media(self):
        drive = self.mgr.get_optical_drive_status("lg_bh10ls30")
        caps = drive["capabilities"]
        self.assertTrue(caps["bd_write"])
        self.assertTrue(caps["m_disc_support"])
        self.assertTrue(caps["lightscribe_supported"])

        # Update media status
        updated = self.mgr.update_optical_media("lg_bh10ls30", media_loaded=True, media_type="bd_r")
        self.assertTrue(updated["media_loaded"])
        self.assertEqual(updated["media_type"], "bd_r")

    def test_tray_command_generation(self):
        cmd = self.mgr.generate_tray_command("lg_bh10ls30", "eject")
        self.assertEqual(cmd["action"], "eject")
        self.assertIn("eject", cmd["args"])

        cmd_close = self.mgr.generate_tray_command("lg_bh10ls30", "close")
        self.assertEqual(cmd_close["action"], "close")
        self.assertIn("-t", cmd_close["args"])

    def test_lightscribe_label_generation(self):
        label = self.mgr.generate_lightscribe_label(
            drive_id="lg_bh10ls30",
            title="GOD OS Backup Disc",
            subtitle="Release 0.1 Alpha",
        )
        self.assertEqual(label["title"], "GOD OS Backup Disc")
        self.assertIn("<svg", label["svg_layout"])
        self.assertIn("#D4AF37", label["svg_layout"])  # Gold signature accent
        self.assertIn("#FF7900", label["svg_layout"])  # Orange accent
        self.assertIn("GOD OS Backup Disc", label["svg_layout"])


if __name__ == "__main__":
    unittest.main()

import json
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "characters" / "character_engine.py"
import sys
sys.path.insert(0, str(SCRIPT.parent))
import character_engine as ce


class CharacterEngineTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmpdir.cleanup)
        self.root = Path(self.tmpdir.name)

        self.cfg_file = self.root / "state.json"
        self.presets_dir = self.root / "presets"

        # Copy reference preset
        ref_src = Path(__file__).resolve().parents[1] / "characters" / "presets"
        import shutil
        shutil.copytree(ref_src, self.presets_dir)

        self.engine = ce.CharacterEngine(config_file=self.cfg_file, presets_dir=self.presets_dir)

    def test_default_apollo_character(self):
        char = self.engine.active_character
        self.assertEqual(char["character_id"], "god-apollo-avatar")
        self.assertEqual(char["name"], "Apollo – Solar Intelligence")
        self.assertEqual(char["render_mode"], "canvas_2d_3d")
        self.assertEqual(char["rating"], "all_ages")
        self.assertEqual(self.engine.state["current_state"], "IDLE")

    def test_event_trigger_state_transitions(self):
        # 1. Wake word triggers LISTENING
        st1 = self.engine.trigger_event("wake_word_detected")
        self.assertEqual(st1, "LISTENING")
        self.assertEqual(self.engine.state["current_state"], "LISTENING")

        # 2. JARVIS thinking triggers THINKING
        st2 = self.engine.trigger_event("jarvis_thinking")
        self.assertEqual(st2, "THINKING")

        # 3. System alert triggers ALERT
        st3 = self.engine.trigger_event("system_alert")
        self.assertEqual(st3, "ALERT")

    def test_parental_control_blocks_restricted_content(self):
        # Define mock 18+ restricted character
        restricted_char = {
            "character_id": "char-adult-exclusive",
            "name": "Adult Exclusive Avatar",
            "version": "1.0.0",
            "render_mode": "transparent_video",
            "rating": "restricted_18",
            "states": {s: {"animation": "anim"} for s in ce.VALID_STATES},
        }

        # Attempt to set without authorization must fail
        with self.assertRaises(ce.ParentalControlError):
            self.engine.set_active_character(restricted_char)

        # Authorized switch with valid PIN succeeds
        applied = self.engine.set_active_character(restricted_char, auth_pin="1337")
        self.assertEqual(applied["character_id"], "char-adult-exclusive")

    def test_visibility_and_mute_controls(self):
        self.assertTrue(self.engine.state["is_visible"])
        self.engine.set_visibility(False)
        self.assertFalse(self.engine.state["is_visible"])

        self.assertFalse(self.engine.state["is_muted"])
        self.engine.set_mute(True)
        self.assertTrue(self.engine.state["is_muted"])

    def test_export_and_apply_godcharacter_archive(self):
        out_pkg = self.root / "custom_apollo.godcharacter"
        self.engine.export_godcharacter_package(
            char_dir=self.presets_dir / "apollo",
            output_path=out_pkg,
        )
        self.assertTrue(out_pkg.is_file())

        # Apply from archive
        applied = self.engine.set_active_character(out_pkg)
        self.assertEqual(applied["character_id"], "god-apollo-avatar")


if __name__ == "__main__":
    unittest.main()

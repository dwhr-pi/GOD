import json
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "appearance" / "appearance_engine.py"
import sys
sys.path.insert(0, str(SCRIPT.parent))
import appearance_engine as ape


class AppearanceEngineTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmpdir.cleanup)
        self.root = Path(self.tmpdir.name)

        self.themes_dir = self.root / "themes"
        self.state_file = self.root / "state" / "active.json"

        # Copy reference signature theme
        sig_src = Path(__file__).resolve().parents[1] / "appearance" / "themes" / "black-gold-universe"
        dest_sig = self.themes_dir / "black-gold-universe"
        dest_sig.parent.mkdir(parents=True, exist_ok=True)
        import shutil
        shutil.copytree(sig_src, dest_sig)

        self.engine = ape.AppearanceEngine(themes_dir=self.themes_dir, state_file=self.state_file)

    def test_signature_theme_colors(self):
        colors = self.engine.get_colors()
        self.assertEqual(colors["background"], "#050505")
        self.assertEqual(colors["surface"], "#171717")
        self.assertEqual(colors["accent"], "#FF7900")
        self.assertEqual(colors["highlight"], "#D4AF37")
        self.assertEqual(colors["space_blue"], "#003B80")
        self.assertEqual(colors["text"], "#E5E5E5")
        self.assertEqual(colors["text_highlight"], "#FFFFFF")

    def test_theme_sdk_validator_rejects_invalid_hex(self):
        with self.assertRaises(ape.ThemeValidationError):
            ape.validate_hex_color("invalid_color")
        with self.assertRaises(ape.ThemeValidationError):
            ape.validate_hex_color("#12345Z")

    def test_control_center_color_modification_and_reset(self):
        # Update accent color via Control Center API
        updated = self.engine.set_color("accent", "#FF8800")
        self.assertEqual(updated["accent"], "#FF8800")
        self.assertEqual(self.engine.get_colors()["accent"], "#FF8800")

        # Verify state persistence
        reloaded = ape.AppearanceEngine(themes_dir=self.themes_dir, state_file=self.state_file)
        self.assertEqual(reloaded.get_colors()["accent"], "#FF8800")

        # Reset back to theme defaults
        resetted = self.engine.reset_colors()
        self.assertEqual(resetted["accent"], "#FF7900")

    def test_css_export_contains_all_variables(self):
        css = self.engine.export_css()
        self.assertIn("--god-color-background: #050505;", css)
        self.assertIn("--god-color-surface: #171717;", css)
        self.assertIn("--god-color-accent: #FF7900;", css)
        self.assertIn("--god-color-highlight: #D4AF37;", css)
        self.assertIn("--god-color-space-blue: #003B80;", css)
        self.assertIn(".god-window", css)
        self.assertIn(".god-start-menu", css)
        self.assertIn(".god-taskbar", css)

    def test_package_and_apply_godtheme_tarball(self):
        pkg_file = self.root / "custom.godtheme"
        self.engine.export_godtheme_package(
            theme_dir=self.themes_dir / "black-gold-universe",
            output_path=pkg_file,
        )
        self.assertTrue(pkg_file.is_file())

        # Apply from archive
        applied = self.engine.apply_theme(pkg_file)
        self.assertEqual(applied["name"], "GOD Black & Gold Universe")


if __name__ == "__main__":
    unittest.main()

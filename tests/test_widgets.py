import json
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "widgets" / "widget_engine.py"
import sys
sys.path.insert(0, str(SCRIPT.parent))
import widget_engine as we


class WidgetEngineTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmpdir.cleanup)
        self.root = Path(self.tmpdir.name)

        self.cfg_file = self.root / "widgets.json"
        self.engine = we.WidgetEngine(config_file=self.cfg_file)

    def test_default_system_widgets(self):
        w = self.engine.widgets
        self.assertIn("widget-cpu", w)
        self.assertIn("widget-ram", w)
        self.assertIn("widget-storage", w)
        self.assertIn("widget-clock", w)

        self.assertEqual(w["widget-cpu"]["type"], "cpu")
        self.assertTrue(w["widget-cpu"]["visible"])

    def test_add_and_remove_widget(self):
        new_w = self.engine.add_widget("widget-notes", "custom_notes", "Notizen", x=100, y=200)
        self.assertEqual(new_w["id"], "widget-notes")
        self.assertIn("widget-notes", self.engine.widgets)

        # Invalid type must fail
        with self.assertRaises(we.WidgetError):
            self.engine.add_widget("widget-fail", "invalid_type", "Fehler")

        # Remove
        self.engine.remove_widget("widget-notes")
        self.assertNotIn("widget-notes", self.engine.widgets)

    def test_update_telemetry(self):
        updated = self.engine.update_telemetry("widget-cpu", {"usage_pct": 45, "temp_c": 52})
        self.assertEqual(updated["usage_pct"], 45)
        self.assertEqual(updated["temp_c"], 52)
        self.assertEqual(self.engine.widgets["widget-cpu"]["telemetry"]["usage_pct"], 45)

    def test_set_visibility(self):
        self.assertTrue(self.engine.widgets["widget-ram"]["visible"])
        self.engine.set_visibility("widget-ram", False)
        self.assertFalse(self.engine.widgets["widget-ram"]["visible"])

    def test_export_widgets_css_styling(self):
        css = self.engine.export_widgets_css()
        self.assertIn(".god-widget-container", css)
        self.assertIn("#D4AF37", css)  # Signature Gold
        self.assertIn("#FF7900", css)  # Accent Orange
        self.assertIn("backdrop-filter", css)


if __name__ == "__main__":
    unittest.main()

import json
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "desktop" / "desktop_organizer.py"
import sys
sys.path.insert(0, str(SCRIPT.parent))
import desktop_organizer as dorg


class DesktopOrganizerTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmpdir.cleanup)
        self.root = Path(self.tmpdir.name)

        self.fences_cfg = self.root / "fences.json"
        self.dock_cfg = self.root / "dock.json"

        self.organizer = dorg.DesktopOrganizer(config_file=self.fences_cfg)
        self.dock = dorg.DockEngine(config_file=self.dock_cfg)

    def test_group_creation_and_deletion(self):
        # Create group
        grp = self.organizer.create_group("grp-media", "Medien & Audio", x=50, y=80, width=300, height=250)
        self.assertEqual(grp["title"], "Medien & Audio")
        self.assertIn("grp-media", self.organizer.groups)

        # Duplicate ID must fail
        with self.assertRaises(dorg.OrganizerError):
            self.organizer.create_group("grp-media", "Duplicate")

        # Delete group
        self.organizer.delete_group("grp-media")
        self.assertNotIn("grp-media", self.organizer.groups)

    def test_items_and_auto_sorting(self):
        self.organizer.create_group("test-group", "Test", sort_rule="name")
        self.organizer.add_item_to_group("test-group", {"id": "item-z", "name": "Zebra", "type": "txt"})
        self.organizer.add_item_to_group("test-group", {"id": "item-a", "name": "Ant", "type": "txt"})

        items = self.organizer.groups["test-group"]["items"]
        # Sorted by name
        self.assertEqual(items[0]["name"], "Ant")
        self.assertEqual(items[1]["name"], "Zebra")

    def test_rollup_toggle(self):
        self.organizer.create_group("grp-rollup", "Rollup Test")
        self.assertFalse(self.organizer.groups["grp-rollup"]["is_rolled_up"])

        # Toggle to True
        state = self.organizer.toggle_rollup("grp-rollup")
        self.assertTrue(state)
        self.assertTrue(self.organizer.groups["grp-rollup"]["is_rolled_up"])

        # Toggle back to False
        state2 = self.organizer.toggle_rollup("grp-rollup")
        self.assertFalse(state2)

    def test_desktop_visibility_toggle(self):
        self.assertTrue(self.organizer.all_visible)
        v = self.organizer.toggle_desktop_visibility()
        self.assertFalse(v)
        v2 = self.organizer.toggle_desktop_visibility()
        self.assertTrue(v2)

    def test_dock_pin_unpin_and_position(self):
        # Pin new app
        self.dock.pin_app("calc", "Taschenrechner", "god-calc", icon="calc_gold")
        pinned_ids = [a["id"] for a in self.dock.dock["pinned_apps"]]
        self.assertIn("calc", pinned_ids)

        # Unpin app
        self.dock.unpin_app("calc")
        pinned_ids2 = [a["id"] for a in self.dock.dock["pinned_apps"]]
        self.assertNotIn("calc", pinned_ids2)

        # Position change
        self.dock.set_position("left")
        self.assertEqual(self.dock.dock["position"], "left")

        # Running apps
        self.dock.update_running_apps(["god-terminal"])
        self.assertEqual(self.dock.dock["running_indicators"], ["god-terminal"])

    def test_export_desktop_css_styling(self):
        css = dorg.export_desktop_css(self.organizer, self.dock)
        self.assertIn(".god-fence-container", css)
        self.assertIn(".god-fence-titlebar", css)
        self.assertIn("#D4AF37", css)  # Signature Gold
        self.assertIn("#FF7900", css)  # Signature Orange
        self.assertIn("backdrop-filter", css)


if __name__ == "__main__":
    unittest.main()

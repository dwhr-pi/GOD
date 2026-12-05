import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "notifications" / "notification_engine.py"
import sys
sys.path.insert(0, str(SCRIPT.parent))
import notification_engine as ne


class NotificationEngineTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmpdir.cleanup)
        self.root = Path(self.tmpdir.name)

        self.hist_file = self.root / "history.json"
        self.cfg_file = self.root / "config.json"
        self.engine = ne.NotificationEngine(history_file=self.hist_file, config_file=self.cfg_file)

    def test_post_notification(self):
        notif = self.engine.post_notification("Update verfügbar", "GOD Alpha 0.1.0 steht bereit.", app_id="god.update")
        self.assertEqual(notif["title"], "Update verfügbar")
        self.assertEqual(notif["priority"], "NORMAL")
        self.assertFalse(notif["suppressed_by_dnd"])
        self.assertEqual(len(self.engine.history), 1)

    def test_dnd_mode_suppression_and_critical_bypass(self):
        self.engine.set_dnd_mode(enabled=True, allow_critical=True)

        # Normal priority -> suppressed
        n1 = self.engine.post_notification("Info", "Normaler Hinweis", priority="NORMAL")
        self.assertTrue(n1["suppressed_by_dnd"])

        # Critical priority -> NOT suppressed
        n2 = self.engine.post_notification("Achtung", "Kritischer Hardwarefehler", priority="CRITICAL")
        self.assertFalse(n2["suppressed_by_dnd"])

    def test_lockscreen_privacy_redaction(self):
        self.engine.set_lockscreen_privacy(True)
        n = self.engine.post_notification("Private Nachricht", "Geheimer OTP Code: 123456")

        # Display on lockscreen -> redacted
        disp_locked = self.engine.get_display_notification(n["id"], is_lockscreen=True)
        self.assertTrue(disp_locked["is_redacted"])
        self.assertNotIn("123456", disp_locked["message"])
        self.assertIn("Datenschutz", disp_locked["message"])

        # Display unlocked -> full message
        disp_unlocked = self.engine.get_display_notification(n["id"], is_lockscreen=False)
        self.assertFalse(disp_unlocked["is_redacted"])
        self.assertIn("123456", disp_unlocked["message"])

    def test_quick_action_execution(self):
        actions = [{"id": "act-restart", "title": "Jetzt Neustarten"}]
        n = self.engine.post_notification("Neustart erforderlich", "Kernel aktualisiert", actions=actions)

        res = self.engine.execute_action(n["id"], "act-restart")
        self.assertEqual(res["status"], "EXECUTED")
        self.assertEqual(res["action_title"], "Jetzt Neustarten")

        # Status must now be read
        self.assertEqual(self.engine.history[0]["status"], "read")

    def test_dismiss_and_clear_all(self):
        n = self.engine.post_notification("Meldung", "Test")
        self.engine.dismiss_notification(n["id"])
        self.assertEqual(self.engine.history[0]["status"], "dismissed")

        self.engine.post_notification("Meldung 2", "Test 2")
        self.engine.clear_all()
        self.assertTrue(all(item["status"] == "dismissed" for item in self.engine.history))

    def test_invalid_priority_raises_error(self):
        with self.assertRaises(ne.NotificationError):
            self.engine.post_notification("Fehler", "Ungültig", priority="URGENT_INVALID")


if __name__ == "__main__":
    unittest.main()

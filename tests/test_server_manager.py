import json
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "server" / "server_manager.py"
import sys
sys.path.insert(0, str(SCRIPT.parent))
import server_manager as sm


class ServerManagerTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmpdir.cleanup)
        self.root = Path(self.tmpdir.name)

        self.cfg_file = self.root / "server_config.json"
        self.mgr = sm.ServerManager(config_file=self.cfg_file)

    def test_default_headless_status(self):
        status = self.mgr.get_server_status()
        self.assertEqual(status["mode"], "HEADLESS")
        self.assertEqual(status["systemd_target"], "multi-user.target")
        self.assertEqual(status["active_stack"], "minimal_headless")
        self.assertTrue(status["firewall_active"])
        self.assertGreaterEqual(status["running_services_count"], 1)

    def test_switch_operating_mode(self):
        res = self.mgr.set_operating_mode("DESKTOP_GUI")
        self.assertEqual(res["mode"], "DESKTOP_GUI")
        self.assertEqual(res["systemd_target"], "graphical.target")

        res_headless = self.mgr.set_operating_mode("HEADLESS")
        self.assertEqual(res_headless["mode"], "HEADLESS")
        self.assertEqual(res_headless["systemd_target"], "multi-user.target")

        with self.assertRaises(sm.ServerManagementError):
            self.mgr.set_operating_mode("INVALID_MODE")

    def test_configure_service_and_firewall_sync(self):
        # Enable Samba on port 445
        srv = self.mgr.configure_service("samba", enabled=True, port=445)
        self.assertTrue(srv["enabled"])
        self.assertEqual(srv["status"], "RUNNING")

        allowed_ports = self.mgr.config["firewall"]["allowed_ports"]
        self.assertIn(445, allowed_ports)

        # Disable Samba
        srv_disabled = self.mgr.configure_service("samba", enabled=False)
        self.assertFalse(srv_disabled["enabled"])
        self.assertNotIn(445, self.mgr.config["firewall"]["allowed_ports"])

    def test_enable_server_stack(self):
        stack_res = self.mgr.enable_server_stack("nas_storage")
        self.assertEqual(stack_res["stack"], "nas_storage")
        self.assertIn("samba", stack_res["enabled_services"])
        self.assertIn("nfs", stack_res["enabled_services"])
        self.assertIn("ssh", stack_res["enabled_services"])

        services = self.mgr.list_services()
        self.assertTrue(services["samba"]["enabled"])
        self.assertTrue(services["nfs"]["enabled"])
        self.assertFalse(services["caddy"]["enabled"])

    def test_generate_console_banner(self):
        banner = self.mgr.generate_console_banner(ip_address="10.0.0.50")
        self.assertIn("GOD General Operation Device", banner)
        self.assertIn("Server Edition", banner)
        self.assertIn("10.0.0.50", banner)
        self.assertIn("multi-user.target", banner)

    def test_generate_web_dashboard_html(self):
        dash_file = self.root / "test_dashboard.html"
        res = self.mgr.generate_web_dashboard_html(target_file=dash_file)
        self.assertTrue(dash_file.is_file())
        self.assertGreater(res["size_bytes"], 500)

        html_text = dash_file.read_text(encoding="utf-8")
        self.assertIn("GOD SERVER EDITION", html_text)
        self.assertIn("#D4AF37", html_text)  # Signature Gold color
        self.assertIn("OpenSSH Daemon", html_text)

    def test_perform_security_audit(self):
        audit = self.mgr.perform_security_audit()
        self.assertIn(audit["overall_status"], ("PASS", "WARN"))

        checks = {c["check"]: c["status"] for c in audit["checks"]}
        self.assertEqual(checks["ssh_root_login_disabled"], "PASS")
        self.assertEqual(checks["ssh_password_auth_disabled"], "PASS")
        self.assertEqual(checks["firewall_active"], "PASS")


if __name__ == "__main__":
    unittest.main()

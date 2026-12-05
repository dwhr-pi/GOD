#!/usr/bin/env python3
"""SOURCE BUILD: GOD Server & Headless Manager (Phase 11, REQ-0150).

Manages headless server operations, service lifecycles (SSH, Web Dashboard,
Podman, Samba, NFS, Caddy), server stacks (NAS, Container Node, Web Cluster),
console MOTD banners, standalone Web Management dashboard generation,
and security hardening audits.
"""
import argparse
import json
import os
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

COMPAT_DIR = Path(__file__).resolve().parent
REPO_ROOT = COMPAT_DIR.parent
DEFAULT_CONFIG_FILE = REPO_ROOT / "dist" / "server" / "server_config.json"
DEFAULT_DASHBOARD_FILE = REPO_ROOT / "dist" / "server" / "dashboard.html"

VALID_MODES = ("HEADLESS", "DESKTOP_GUI")

DEFAULT_SERVICES = {
    "ssh": {
        "name": "OpenSSH Daemon",
        "description": "Secure Shell remote terminal access",
        "port": 22,
        "enabled": True,
        "status": "RUNNING",
        "permit_root_login": False,
        "password_authentication": False,
        "key_only_auth": True,
    },
    "web_dashboard": {
        "name": "GOD Web Management Dashboard",
        "description": "Lightweight web console for remote management and telemetry",
        "port": 8443,
        "enabled": True,
        "status": "RUNNING",
        "ssl_enabled": True,
        "token_auth": True,
    },
    "podman": {
        "name": "Podman OCI Container Engine",
        "description": "Rootless container runtime and socket service",
        "port": None,
        "enabled": False,
        "status": "STOPPED",
        "rootless": True,
    },
    "samba": {
        "name": "Samba SMB/CIFS File Sharing",
        "description": "Cross-platform network storage and folder sharing",
        "port": 445,
        "enabled": False,
        "status": "STOPPED",
        "shares": ["/data/public", "/data/backups"],
    },
    "nfs": {
        "name": "NFSv4 Network File System",
        "description": "High-performance POSIX distributed file system",
        "port": 2049,
        "enabled": False,
        "status": "STOPPED",
        "exports": ["/data/shared"],
    },
    "caddy": {
        "name": "Caddy Reverse Proxy",
        "description": "Automated TLS reverse proxy and HTTP/3 web server",
        "port": 443,
        "enabled": False,
        "status": "STOPPED",
        "auto_https": True,
    },
    "node_exporter": {
        "name": "Prometheus Node Exporter",
        "description": "Hardware and OS metrics exporter for monitoring",
        "port": 9100,
        "enabled": False,
        "status": "STOPPED",
    },
}

SERVER_STACKS = {
    "minimal_headless": {
        "name": "Minimal Headless Server",
        "description": "Basic server core with SSH and secure Web Dashboard.",
        "services": ["ssh", "web_dashboard"],
    },
    "container_node": {
        "name": "Container & Compute Node",
        "description": "Headless application container host with Podman and Prometheus metrics.",
        "services": ["ssh", "web_dashboard", "podman", "node_exporter"],
    },
    "nas_storage": {
        "name": "Network Attached Storage (NAS)",
        "description": "High-performance file server with Samba SMB and NFSv4 shares.",
        "services": ["ssh", "web_dashboard", "samba", "nfs"],
    },
    "web_cluster": {
        "name": "Edge Web & Application Cluster",
        "description": "Web-facing edge server with Caddy TLS reverse proxy and container runtime.",
        "services": ["ssh", "web_dashboard", "caddy", "podman"],
    },
}


class ServerManagementError(Exception):
    """Base exception for server management operations."""


class ServerManager:
    def __init__(self, config_file=None):
        self.config_file = Path(config_file) if config_file else DEFAULT_CONFIG_FILE
        self.config_file.parent.mkdir(parents=True, exist_ok=True)
        self.config = self._load_config()

    def _load_config(self):
        if self.config_file.is_file():
            try:
                return json.loads(self.config_file.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                return self._create_default_config()
        return self._create_default_config()

    def _save_config(self):
        self.config_file.parent.mkdir(parents=True, exist_ok=True)
        self.config_file.write_text(json.dumps(self.config, indent=2), encoding="utf-8")

    def _create_default_config(self):
        return {
            "schema_version": 1,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "mode": "HEADLESS",
            "hostname": "god-server",
            "default_systemd_target": "multi-user.target",
            "active_stack": "minimal_headless",
            "services": DEFAULT_SERVICES,
            "firewall": {
                "enabled": True,
                "type": "nftables",
                "allowed_ports": [22, 8443],
            },
        }

    def get_server_status(self):
        """Returns the current operating mode, systemd target, active stack and services overview."""
        services = self.config.get("services", {})
        running_count = sum(1 for s in services.values() if s.get("status") == "RUNNING" and s.get("enabled"))
        enabled_count = sum(1 for s in services.values() if s.get("enabled"))

        return {
            "mode": self.config.get("mode", "HEADLESS"),
            "hostname": self.config.get("hostname", "god-server"),
            "systemd_target": self.config.get("default_systemd_target", "multi-user.target"),
            "active_stack": self.config.get("active_stack", "minimal_headless"),
            "total_services": len(services),
            "enabled_services_count": enabled_count,
            "running_services_count": running_count,
            "firewall_active": self.config.get("firewall", {}).get("enabled", True),
        }

    def set_operating_mode(self, mode):
        """Switches between HEADLESS mode (multi-user.target) and DESKTOP_GUI mode (graphical.target)."""
        if mode not in VALID_MODES:
            raise ServerManagementError(f"Ungueltiger Betriebsmodus: {mode} (Zulaessig: {VALID_MODES})")

        self.config["mode"] = mode
        if mode == "HEADLESS":
            self.config["default_systemd_target"] = "multi-user.target"
        else:
            self.config["default_systemd_target"] = "graphical.target"

        self._save_config()
        return {
            "mode": self.config["mode"],
            "systemd_target": self.config["default_systemd_target"],
            "command_to_apply": f"systemctl set-default {self.config['default_systemd_target']}",
        }

    def list_services(self):
        """Lists all managed server services and their configuration."""
        return self.config.get("services", {})

    def configure_service(self, service_name, enabled=None, port=None, permit_root_login=None):
        """Configures a specific server service."""
        services = self.config.get("services", {})
        if service_name not in services:
            raise ServerManagementError(f"Dienst nicht registriert: {service_name}")

        srv = services[service_name]
        if enabled is not None:
            srv["enabled"] = bool(enabled)
            srv["status"] = "RUNNING" if enabled else "STOPPED"

            # Sync firewall ports
            port_val = srv.get("port")
            allowed = self.config.setdefault("firewall", {}).setdefault("allowed_ports", [])
            if port_val:
                if enabled and port_val not in allowed:
                    allowed.append(port_val)
                elif not enabled and port_val in allowed:
                    allowed.remove(port_val)

        if port is not None:
            srv["port"] = int(port)

        if permit_root_login is not None and service_name == "ssh":
            srv["permit_root_login"] = bool(permit_root_login)

        self._save_config()
        return srv

    def enable_server_stack(self, stack_id):
        """Applies a predefined server stack, enabling all constituent services."""
        if stack_id not in SERVER_STACKS:
            raise ServerManagementError(
                f"Unbekannter Server-Stack: {stack_id} (Zulaessig: {list(SERVER_STACKS.keys())})"
            )

        stack = SERVER_STACKS[stack_id]
        services = self.config.get("services", {})

        # Disable all services first, then enable stack services
        for srv in services.values():
            srv["enabled"] = False
            srv["status"] = "STOPPED"

        for s_name in stack["services"]:
            if s_name in services:
                services[s_name]["enabled"] = True
                services[s_name]["status"] = "RUNNING"

        self.config["active_stack"] = stack_id
        # Sync firewall allowed ports
        allowed_ports = [
            services[s]["port"]
            for s in stack["services"]
            if s in services and services[s].get("port")
        ]
        self.config.setdefault("firewall", {})["allowed_ports"] = sorted(list(set(allowed_ports)))

        self._save_config()
        return {
            "stack": stack_id,
            "name": stack["name"],
            "enabled_services": stack["services"],
            "allowed_ports": self.config["firewall"]["allowed_ports"],
        }

    def generate_console_banner(self, ip_address="192.168.1.100"):
        """Generates the TTY / MOTD console login banner in GOD Server styling."""
        status = self.get_server_status()
        dashboard_port = self.config.get("services", {}).get("web_dashboard", {}).get("port", 8443)
        ssh_port = self.config.get("services", {}).get("ssh", {}).get("port", 22)

        banner = (
            "======================================================================\n"
            "   ____  ____  ____     ____  ______ ____  _    __ _____ ____\n"
            "  / __ \\/ __ \\/ __ \\   / __ \\/ ____// __ \\| |  / // ____// __ \\\n"
            " / / / / / / / / / /  / / / / __/  / /_/ /| | / // __/  / /_/ /\n"
            "/ /_/ / /_/ / /_/ /  / /_/ / /___ / _, _/ | |/ // /___ / _, _/\n"
            "\\____/\\____/_____/  /_____/_____//_/ |_|  |___//_____//_/ |_|\n"
            "======================================================================\n"
            f" GOD General Operation Device – Server Edition (Codename: Alpha – Apollo)\n"
            f" Hostname      : {status['hostname']}\n"
            f" Operating Mode: {status['mode']} ({status['systemd_target']})\n"
            f" Active Stack  : {status['active_stack']}\n"
            f" IP Address    : {ip_address}\n"
            f" SSH Endpoint  : ssh://{ip_address}:{ssh_port}\n"
            f" Web Dashboard : https://{ip_address}:{dashboard_port}\n"
            f" Active Dæmons : {status['running_services_count']}/{status['total_services']} services running\n"
            " Security Policy: Offline-First · Key-Only SSH · Non-Root Containerized\n"
            "======================================================================\n"
        )
        return banner

    def generate_web_dashboard_html(self, target_file=None):
        """Generates the standalone HTML/CSS web management dashboard in Black & Gold palette."""
        out_file = Path(target_file) if target_file else DEFAULT_DASHBOARD_FILE
        out_file.parent.mkdir(parents=True, exist_ok=True)

        status = self.get_server_status()
        services = self.config.get("services", {})

        service_rows = ""
        for s_id, s_info in services.items():
            badge_color = "#D4AF37" if s_info["status"] == "RUNNING" else "#555555"
            badge_bg = "#221A00" if s_info["status"] == "RUNNING" else "#1A1A1A"
            port_text = f"Port: {s_info['port']}" if s_info.get("port") else "Internal"
            service_rows += f"""
            <tr style="border-bottom: 1px solid #252525;">
              <td style="padding: 12px; font-weight: bold; color: #FFFFFF;">{s_info['name']}</td>
              <td style="padding: 12px; color: #AAAAAA;">{s_info['description']}</td>
              <td style="padding: 12px; font-family: monospace; color: #FF7900;">{port_text}</td>
              <td style="padding: 12px;">
                <span style="background: {badge_bg}; color: {badge_color}; padding: 4px 10px; border-radius: 4px; border: 1px solid {badge_color}; font-size: 11px; font-weight: bold;">
                  {s_info['status']}
                </span>
              </td>
            </tr>
            """

        html_content = f"""<!DOCTYPE html>
<html lang="de">
<head>
  <meta charset="UTF-8">
  <title>GOD Server Management Dashboard</title>
  <style>
    body {{
      background-color: #050505;
      color: #E5E5E5;
      font-family: 'Segoe UI', Ubuntu, sans-serif;
      margin: 0;
      padding: 24px;
    }}
    .header {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      border-bottom: 2px solid #D4AF37;
      padding-bottom: 16px;
      margin-bottom: 24px;
    }}
    .title {{
      font-size: 24px;
      font-weight: bold;
      color: #D4AF37;
      letter-spacing: 1px;
    }}
    .badge-mode {{
      background: #171717;
      border: 1px solid #FF7900;
      color: #FF7900;
      padding: 6px 14px;
      border-radius: 4px;
      font-weight: bold;
      font-size: 13px;
    }}
    .card-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
      gap: 16px;
      margin-bottom: 24px;
    }}
    .card {{
      background: #171717;
      border: 1px solid #2a2a2a;
      border-radius: 6px;
      padding: 16px;
    }}
    .card-val {{
      font-size: 28px;
      font-weight: bold;
      color: #D4AF37;
      margin-top: 8px;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      background: #121212;
      border: 1px solid #222222;
      border-radius: 6px;
      overflow: hidden;
    }}
    th {{
      background: #1a1a1a;
      color: #D4AF37;
      text-align: left;
      padding: 12px;
      font-size: 13px;
      text-transform: uppercase;
      letter-spacing: 0.5px;
    }}
  </style>
</head>
<body>
  <div class="header">
    <div class="title">GOD SERVER EDITION &bull; WEB MANAGEMENT</div>
    <div class="badge-mode">MODE: {status['mode']}</div>
  </div>

  <div class="card-grid">
    <div class="card">
      <div style="color: #888; font-size: 12px;">ACTIVE STACK</div>
      <div class="card-val" style="font-size: 20px;">{status['active_stack']}</div>
    </div>
    <div class="card">
      <div style="color: #888; font-size: 12px;">SERVICES ACTIVE</div>
      <div class="card-val">{status['running_services_count']} / {status['total_services']}</div>
    </div>
    <div class="card">
      <div style="color: #888; font-size: 12px;">SYSTEMD TARGET</div>
      <div class="card-val" style="font-size: 18px; color: #FF7900;">{status['systemd_target']}</div>
    </div>
    <div class="card">
      <div style="color: #888; font-size: 12px;">FIREWALL STATUS</div>
      <div class="card-val" style="font-size: 20px; color: #4CAF50;">{'PROTECTED' if status['firewall_active'] else 'INACTIVE'}</div>
    </div>
  </div>

  <h3 style="color: #D4AF37; margin-bottom: 12px;">Managed Server Daemons &amp; Network Endpoints</h3>
  <table>
    <thead>
      <tr>
        <th>Service Name</th>
        <th>Description</th>
        <th>Endpoint</th>
        <th>Status</th>
      </tr>
    </thead>
    <tbody>
      {service_rows}
    </tbody>
  </table>
</body>
</html>
"""
        out_file.write_text(html_content, encoding="utf-8")
        return {
            "dashboard_path": str(out_file),
            "size_bytes": len(html_content.encode("utf-8")),
        }

    def perform_security_audit(self):
        """Audits security configuration of the server (SSH password auth, root login, firewall)."""
        services = self.config.get("services", {})
        ssh = services.get("ssh", {})
        firewall = self.config.get("firewall", {})

        checks = []
        overall_pass = True

        # Check 1: SSH root login disabled
        root_disabled = not ssh.get("permit_root_login", False)
        checks.append({
            "check": "ssh_root_login_disabled",
            "status": "PASS" if root_disabled else "WARN",
            "message": "Root login via SSH is disabled" if root_disabled else "SSH root login is enabled!",
        })
        if not root_disabled:
            overall_pass = False

        # Check 2: SSH password authentication disabled (key-only)
        pw_disabled = not ssh.get("password_authentication", True)
        checks.append({
            "check": "ssh_password_auth_disabled",
            "status": "PASS" if pw_disabled else "WARN",
            "message": "Key-only SSH authentication enforced" if pw_disabled else "Password authentication is active.",
        })

        # Check 3: Firewall enabled
        fw_enabled = firewall.get("enabled", False)
        checks.append({
            "check": "firewall_active",
            "status": "PASS" if fw_enabled else "FAIL",
            "message": f"Firewall active ({firewall.get('type', 'nftables')})" if fw_enabled else "Firewall disabled!",
        })
        if not fw_enabled:
            overall_pass = False

        return {
            "overall_status": "PASS" if overall_pass else "WARN",
            "audit_timestamp": datetime.now(timezone.utc).isoformat(),
            "checks": checks,
        }


def main():
    parser = argparse.ArgumentParser(
        description="GOD Server & Headless Manager (CLI & Service Engine)"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # status
    subparsers.add_parser("status", help="Get server operating status")

    # set-mode
    mode_p = subparsers.add_parser("set-mode", help="Set operating mode (HEADLESS or DESKTOP_GUI)")
    mode_p.add_argument("mode", choices=list(VALID_MODES))

    # list-services
    subparsers.add_parser("list-services", help="List server services")

    # configure-service
    conf_p = subparsers.add_parser("configure-service", help="Configure server service")
    conf_p.add_argument("service", help="Service ID")
    conf_p.add_argument("--enable", action="store_true", help="Enable service")
    conf_p.add_argument("--disable", action="store_true", help="Disable service")
    conf_p.add_argument("--port", type=int, default=None, help="Service port")

    # enable-stack
    stack_p = subparsers.add_parser("enable-stack", help="Enable server stack bundle")
    stack_p.add_argument("stack", choices=list(SERVER_STACKS.keys()))

    # banner
    banner_p = subparsers.add_parser("banner", help="Generate console TTY MOTD banner")
    banner_p.add_argument("--ip", default="192.168.1.100", help="Display IP address")

    # export-dashboard
    subparsers.add_parser("export-dashboard", help="Generate Web Management dashboard HTML")

    # audit
    subparsers.add_parser("audit", help="Run server security audit")

    args = parser.parse_args()
    mgr = ServerManager()

    if args.command == "status":
        print(json.dumps(mgr.get_server_status(), indent=2))

    elif args.command == "set-mode":
        print(json.dumps(mgr.set_operating_mode(args.mode), indent=2))

    elif args.command == "list-services":
        print(json.dumps(mgr.list_services(), indent=2))

    elif args.command == "configure-service":
        enabled = True if args.enable else (False if args.disable else None)
        print(json.dumps(mgr.configure_service(args.service, enabled=enabled, port=args.port), indent=2))

    elif args.command == "enable-stack":
        print(json.dumps(mgr.enable_server_stack(args.stack), indent=2))

    elif args.command == "banner":
        print(mgr.generate_console_banner(args.ip))

    elif args.command == "export-dashboard":
        print(json.dumps(mgr.generate_web_dashboard_html(), indent=2))

    elif args.command == "audit":
        print(json.dumps(mgr.perform_security_audit(), indent=2))


if __name__ == "__main__":
    main()

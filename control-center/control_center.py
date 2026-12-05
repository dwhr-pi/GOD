#!/usr/bin/env python3
"""SOURCE BUILD: GOD Control Center Engine (Phase 6).

Central unified administration center aggregating Appearance (themes/colors),
Module Manager (.godmodule state), AppStore software management, and Hardware profiles.
"""
import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

CC_DIR = Path(__file__).resolve().parent
REPO_ROOT = CC_DIR.parent

# Register sys.path for internal GOD subsystems
sys.path.insert(0, str(REPO_ROOT / "appearance"))
sys.path.insert(0, str(REPO_ROOT / "modules"))
sys.path.insert(0, str(REPO_ROOT / "appstore"))

import appearance_engine as ape
import module_manager as mm
import appstore_engine as ae


class ControlCenterError(Exception):
    """Base exception for Control Center operations."""


class ControlCenterEngine:
    def __init__(self, appearance_eng=None, module_mgr=None, appstore_eng=None, hardware_profile_path=None):
        self.appearance = appearance_eng or ape.AppearanceEngine()
        self.modules = module_mgr or mm.ModuleManager()
        self.appstore = appstore_eng or ae.AppStoreEngine(module_mgr=self.modules)
        self.hw_profile_path = Path(hardware_profile_path) if hardware_profile_path else (REPO_ROOT / "hardware-profile.yaml")

    def get_hardware_summary(self):
        """Load and summarize current system hardware profile."""
        if self.hw_profile_path.is_file():
            try:
                content = self.hw_profile_path.read_text(encoding="utf-8")
                # Parse YAML / JSON
                try:
                    import yaml
                    return yaml.safe_load(content)
                except ImportError:
                    return json.loads(content)
            except Exception as e:
                return {"status": "error", "message": f"Could not parse hardware profile: {e}"}

        return {
            "status": "unprofiled",
            "message": "Hardware profile not yet generated. Run Mini-GOD detection engine.",
        }

    def get_system_overview(self):
        """Aggregate comprehensive system status across all operating system domains."""
        active_theme = self.appearance.active_theme
        installed_mods = self.modules.list_modules()
        installed_apps = self.appstore.list_installed()
        hw = self.get_hardware_summary()

        overview = {
            "system": {
                "name": "GOD – General Operation Device",
                "version": "0.1.0",
                "timestamp": datetime.now(timezone.utc).isoformat(),
            },
            "appearance": {
                "active_theme": active_theme.get("name", "Unknown"),
                "theme_id": active_theme.get("theme_id", "Unknown"),
                "colors": self.appearance.get_colors(),
            },
            "modules": {
                "total_registered": len(self.modules.registry),
                "installed_count": len([m for m in installed_mods if m["state"] in ("INSTALLED", "ENABLED")]),
                "enabled_count": len([m for m in installed_mods if m["state"] == "ENABLED"]),
                "modules_list": installed_mods,
            },
            "appstore": {
                "installed_apps_count": len(installed_apps),
                "installed_apps": installed_apps,
            },
            "hardware": {
                "cpu": hw.get("cpu", {}).get("model", "unknown") if isinstance(hw, dict) else "unknown",
                "memory_gib": hw.get("memory", {}).get("ram_gib", "unknown") if isinstance(hw, dict) else "unknown",
                "storage_disks": len(hw.get("storage", [])) if isinstance(hw, dict) and isinstance(hw.get("storage"), list) else 0,
            },
        }
        return overview

    # --- Domain 1: Appearance Delegations ---
    def set_theme_color(self, key, hex_value):
        return self.appearance.set_color(key, hex_value)

    def reset_theme_colors(self):
        return self.appearance.reset_colors()

    def apply_desktop_theme(self, theme_input):
        return self.appearance.apply_theme(theme_input)

    def get_desktop_css(self):
        return self.appearance.export_css()

    # --- Domain 2: Module Delegations ---
    def install_system_module(self, module_id):
        return self.modules.install_module(module_id)

    def enable_system_module(self, module_id):
        return self.modules.enable_module(module_id)

    def disable_system_module(self, module_id):
        return self.modules.disable_module(module_id)

    # --- Domain 3: AppStore Delegations ---
    def search_software(self, query="", category=None, source_type=None):
        return self.appstore.search(query=query, category=category, source_type=source_type)

    def install_software(self, package_id, source=None):
        return self.appstore.install_package(package_id, preferred_source=source)

    def check_system_updates(self):
        return self.appstore.check_updates()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command")

    # overview
    subparsers.add_parser("overview", help="Print complete unified system overview")

    # appearance
    p_app = subparsers.add_parser("appearance", help="Appearance management")
    p_app.add_argument("action", choices=["colors", "set-color", "reset", "css"], help="Appearance action")
    p_app.add_argument("--key", help="Color key (e.g. accent, highlight)")
    p_app.add_argument("--hex", help="Hex color code (e.g. #FF7900)")

    # modules
    p_mod = subparsers.add_parser("modules", help="Module management")
    p_mod.add_argument("action", choices=["list", "install", "enable", "disable"], help="Module action")
    p_mod.add_argument("--id", help="Module ID")

    # appstore
    p_appstore = subparsers.add_parser("appstore", help="AppStore management")
    p_appstore.add_argument("action", choices=["search", "install", "updates"], help="AppStore action")
    p_appstore.add_argument("--query", default="", help="Search query")
    p_appstore.add_argument("--id", help="Package ID to install")
    p_appstore.add_argument("--source", help="Preferred source provider")

    # hardware
    subparsers.add_parser("hardware", help="Print system hardware summary")

    args = parser.parse_args()

    engine = ControlCenterEngine()

    if args.command == "overview" or not args.command:
        ov = engine.get_system_overview()
        print(json.dumps(ov, indent=2))
        return 0
    elif args.command == "appearance":
        if args.action == "colors":
            print(json.dumps(engine.appearance.get_colors(), indent=2))
        elif args.action == "set-color":
            if not args.key or not args.hex:
                print("Error: --key and --hex are required for set-color", file=sys.stderr)
                return 1
            res = engine.set_theme_color(args.key, args.hex)
            print(f"Updated {args.key} -> {res[args.key]}")
        elif args.action == "reset":
            res = engine.reset_theme_colors()
            print("Reset colors to theme defaults.")
        elif args.action == "css":
            print(engine.get_desktop_css())
        return 0
    elif args.command == "modules":
        if args.action == "list":
            print(json.dumps(engine.modules.list_modules(), indent=2))
        elif args.action == "install":
            if not args.id:
                print("Error: --id is required for install", file=sys.stderr)
                return 1
            res = engine.install_system_module(args.id)
            print(f"Installed module: {res}")
        elif args.action == "enable":
            engine.enable_system_module(args.id)
            print(f"Enabled module: {args.id}")
        elif args.action == "disable":
            engine.disable_system_module(args.id)
            print(f"Disabled module: {args.id}")
        return 0
    elif args.command == "appstore":
        if args.action == "search":
            results = engine.search_software(query=args.query)
            print(json.dumps(results, indent=2))
        elif args.action == "install":
            if not args.id:
                print("Error: --id is required for install", file=sys.stderr)
                return 1
            res = engine.install_software(args.id, source=args.source)
            print(f"Installed software: {res['name']}")
        elif args.action == "updates":
            up = engine.check_system_updates()
            print(json.dumps(up, indent=2))
        return 0
    elif args.command == "hardware":
        hw = engine.get_hardware_summary()
        print(json.dumps(hw, indent=2))
        return 0

    return 0


if __name__ == "__main__":
    sys.exit(main())

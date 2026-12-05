#!/usr/bin/env python3
"""SOURCE BUILD: GOD Windows & Gaming Compatibility Manager (Phase 9).

Manages isolated Wine/Proton prefixes, Windows 7 / XP compatibility modes,
DirectX-to-Vulkan translation (DXVK/VKD3D), and gaming performance layers
(GameMode, MangoHud overlay).
"""
import argparse
import json
import os
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

COMPAT_DIR = Path(__file__).resolve().parent
REPO_ROOT = COMPAT_DIR.parents[1]
CONFIG_FILE = REPO_ROOT / "dist" / "compatibility" / "wine_prefixes.json"

VALID_WIN_VERSIONS = ("win7", "winxp", "win10", "win11")
VALID_ARCHES = ("win64", "win32")
VALID_RUNNERS = ("wine-staging", "proton-ge", "system-wine", "bottles-vanilla")


class CompatibilityError(Exception):
    """Base exception for Windows compatibility operations."""


class WineCompatibilityManager:
    def __init__(self, config_file=None, storage_root=None):
        self.config_file = Path(config_file) if config_file else CONFIG_FILE
        self.storage_root = Path(storage_root) if storage_root else (REPO_ROOT / "dist" / "wineprefixes")
        self.config_file.parent.mkdir(parents=True, exist_ok=True)
        self.storage_root.mkdir(parents=True, exist_ok=True)

        self.prefixes = self._load_prefixes()

    def _load_prefixes(self):
        if self.config_file.is_file():
            try:
                return json.loads(self.config_file.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                return {}
        return self._create_default_prefixes()

    def _save_prefixes(self):
        self.config_file.parent.mkdir(parents=True, exist_ok=True)
        self.config_file.write_text(json.dumps(self.prefixes, indent=2), encoding="utf-8")

    def _create_default_prefixes(self):
        default_path = str(self.storage_root / "default_win7")
        return {
            "default_win7": {
                "id": "default_win7",
                "name": "Standard Windows 7 Desktop",
                "path": default_path,
                "arch": "win64",
                "windows_version": "win7",
                "runner": "wine-staging",
                "dxvk_enabled": True,
                "vkd3d_enabled": True,
                "gamemode_enabled": True,
                "mangohud_enabled": False,
                "created_at": datetime.now(timezone.utc).isoformat(),
                "installed_apps": [
                    {
                        "id": "notepad_classic",
                        "name": "Classic Notepad",
                        "exe_path": "C:\\windows\\notepad.exe",
                        "args": "",
                    }
                ],
            }
        }

    def create_prefix(self, prefix_id, name=None, windows_version="win7", arch="win64", runner="wine-staging"):
        if prefix_id in self.prefixes:
            raise CompatibilityError(f"Prefix '{prefix_id}' already exists.")
        if windows_version not in VALID_WIN_VERSIONS:
            raise CompatibilityError(f"Invalid Windows version: '{windows_version}'. Allowed: {VALID_WIN_VERSIONS}")
        if arch not in VALID_ARCHES:
            raise CompatibilityError(f"Invalid architecture: '{arch}'. Allowed: {VALID_ARCHES}")
        if runner not in VALID_RUNNERS:
            raise CompatibilityError(f"Invalid runner: '{runner}'. Allowed: {VALID_RUNNERS}")

        p_path = self.storage_root / prefix_id
        p_path.mkdir(parents=True, exist_ok=True)

        self.prefixes[prefix_id] = {
            "id": prefix_id,
            "name": name or prefix_id,
            "path": str(p_path),
            "arch": arch,
            "windows_version": windows_version,
            "runner": runner,
            "dxvk_enabled": True,
            "vkd3d_enabled": True,
            "gamemode_enabled": True,
            "mangohud_enabled": False,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "installed_apps": [],
        }
        self._save_prefixes()
        return self.prefixes[prefix_id]

    def delete_prefix(self, prefix_id):
        if prefix_id not in self.prefixes:
            raise CompatibilityError(f"Prefix '{prefix_id}' not found.")

        p_dir = Path(self.prefixes[prefix_id]["path"])
        if p_dir.exists():
            shutil.rmtree(p_dir)

        del self.prefixes[prefix_id]
        self._save_prefixes()
        return True

    def configure_graphics(self, prefix_id, dxvk=True, vkd3d=True):
        if prefix_id not in self.prefixes:
            raise CompatibilityError(f"Prefix '{prefix_id}' not found.")
        self.prefixes[prefix_id]["dxvk_enabled"] = bool(dxvk)
        self.prefixes[prefix_id]["vkd3d_enabled"] = bool(vkd3d)
        self._save_prefixes()
        return self.prefixes[prefix_id]

    def configure_gaming_features(self, prefix_id, gamemode=True, mangohud=False):
        if prefix_id not in self.prefixes:
            raise CompatibilityError(f"Prefix '{prefix_id}' not found.")
        self.prefixes[prefix_id]["gamemode_enabled"] = bool(gamemode)
        self.prefixes[prefix_id]["mangohud_enabled"] = bool(mangohud)
        self._save_prefixes()
        return self.prefixes[prefix_id]

    def register_app(self, prefix_id, app_id, name, exe_path, args=""):
        if prefix_id not in self.prefixes:
            raise CompatibilityError(f"Prefix '{prefix_id}' not found.")

        apps = self.prefixes[prefix_id]["installed_apps"]
        self.prefixes[prefix_id]["installed_apps"] = [a for a in apps if a["id"] != app_id]

        entry = {
            "id": app_id,
            "name": name,
            "exe_path": str(exe_path),
            "args": args,
            "registered_at": datetime.now(timezone.utc).isoformat(),
        }
        self.prefixes[prefix_id]["installed_apps"].append(entry)
        self._save_prefixes()
        return entry

    def generate_launch_command(self, prefix_id, app_id):
        """Build deterministic execution environment and CLI invocation."""
        if prefix_id not in self.prefixes:
            raise CompatibilityError(f"Prefix '{prefix_id}' not found.")

        pref = self.prefixes[prefix_id]
        app = next((a for a in pref["installed_apps"] if a["id"] == app_id), None)
        if not app:
            raise CompatibilityError(f"Application '{app_id}' not found in prefix '{prefix_id}'.")

        env_vars = {
            "WINEPREFIX": pref["path"],
            "WINEARCH": pref["arch"],
            "WINEDEBUG": "-all",
        }

        if pref["dxvk_enabled"]:
            env_vars["DXVK_ASYNC"] = "1"
        if pref["mangohud_enabled"]:
            env_vars["MANGOHUD"] = "1"

        cmd_tokens = []
        if pref["gamemode_enabled"]:
            cmd_tokens.append("gamemoderun")

        # Select binary runner
        runner_bin = "wine" if pref["runner"] == "system-wine" else pref["runner"]
        cmd_tokens.append(runner_bin)
        cmd_tokens.append(app["exe_path"])
        if app["args"]:
            cmd_tokens.append(app["args"])

        return {
            "prefix_id": prefix_id,
            "app_id": app_id,
            "environment_variables": env_vars,
            "command_tokens": cmd_tokens,
            "full_command_str": " ".join(cmd_tokens),
        }

    def list_prefixes(self):
        return [
            {
                "id": pid,
                "name": data["name"],
                "windows_version": data["windows_version"],
                "arch": data["arch"],
                "runner": data["runner"],
                "apps_count": len(data["installed_apps"]),
            }
            for pid, data in sorted(self.prefixes.items())
        ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command")

    # list
    subparsers.add_parser("list", help="List all Wine prefixes")

    # create
    p_create = subparsers.add_parser("create", help="Create new prefix")
    p_create.add_argument("id", help="Prefix ID")
    p_create.add_argument("--name", help="Display name")
    p_create.add_argument("--win-ver", choices=VALID_WIN_VERSIONS, default="win7", help="Windows version")
    p_create.add_argument("--arch", choices=VALID_ARCHES, default="win64", help="Architecture")
    p_create.add_argument("--runner", choices=VALID_RUNNERS, default="wine-staging", help="Wine runner")

    # delete
    p_del = subparsers.add_parser("delete", help="Delete prefix")
    p_del.add_argument("id", help="Prefix ID")

    # register-app
    p_app = subparsers.add_parser("register-app", help="Register Windows application in prefix")
    p_app.add_argument("prefix_id", help="Prefix ID")
    p_app.add_argument("app_id", help="App ID")
    p_app.add_argument("name", help="App Name")
    p_app.add_argument("exe_path", help="Path to .exe")

    # launch-cmd
    p_launch = subparsers.add_parser("launch-cmd", help="Show launch command for app")
    p_launch.add_argument("prefix_id", help="Prefix ID")
    p_launch.add_argument("app_id", help="App ID")

    args = parser.parse_args()

    mgr = WineCompatibilityManager()

    if args.command == "list" or not args.command:
        print(json.dumps(mgr.list_prefixes(), indent=2))
        return 0
    elif args.command == "create":
        res = mgr.create_prefix(args.id, name=args.name, windows_version=args.win_ver, arch=args.arch, runner=args.runner)
        print(f"Created prefix: {res['id']} ({res['windows_version']} {res['arch']})")
        return 0
    elif args.command == "delete":
        mgr.delete_prefix(args.id)
        print(f"Deleted prefix: {args.id}")
        return 0
    elif args.command == "register-app":
        res = mgr.register_app(args.prefix_id, args.app_id, args.name, args.exe_path)
        print(f"Registered app: {res['name']} in prefix {args.prefix_id}")
        return 0
    elif args.command == "launch-cmd":
        res = mgr.generate_launch_command(args.prefix_id, args.app_id)
        print(json.dumps(res, indent=2))
        return 0

    return 0


if __name__ == "__main__":
    sys.exit(main())

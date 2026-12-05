#!/usr/bin/env python3
"""SOURCE BUILD: GOD Android Compatibility Manager (Waydroid Engine, Phase 9).

Manages Waydroid LXC-based Android containers under Wayland, including
session lifecycle, multi-window integration, ARM translation layers
(libndk for AMD/Intel x86_64 and libhoudini), APK package management,
and Freedesktop .desktop shortcut generation for the GOD desktop.
"""
import argparse
import json
import os
import platform
import shutil
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path

COMPAT_DIR = Path(__file__).resolve().parent
REPO_ROOT = COMPAT_DIR.parents[1]
DEFAULT_CONFIG_FILE = REPO_ROOT / "dist" / "compatibility" / "android_config.json"
DEFAULT_STORAGE_ROOT = REPO_ROOT / "dist" / "android"

VALID_IMAGE_TYPES = ("vanilla", "gapps", "microg")
VALID_TRANSLATION_LAYERS = ("libndk", "libhoudini", "native", "none")
VALID_DISPLAY_MODES = ("multi-window", "full-ui")


class AndroidCompatibilityError(Exception):
    """Base exception for Android / Waydroid operations."""


class WaydroidManager:
    def __init__(self, config_file=None, storage_root=None):
        self.config_file = Path(config_file) if config_file else DEFAULT_CONFIG_FILE
        self.storage_root = Path(storage_root) if storage_root else DEFAULT_STORAGE_ROOT

        self.data_dir = self.storage_root / "data"
        self.apks_dir = self.storage_root / "apks"
        self.apps_dir = self.storage_root / "applications"

        for d in (self.data_dir, self.apks_dir, self.apps_dir):
            d.mkdir(parents=True, exist_ok=True)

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
        host_arch = platform.machine().lower()
        if host_arch in ("x86_64", "amd64"):
            default_translation = "libndk"
            target_arch = "x86_64"
        elif host_arch in ("aarch64", "arm64"):
            default_translation = "native"
            target_arch = "aarch64"
        else:
            default_translation = "none"
            target_arch = host_arch

        return {
            "schema_version": 1,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "status": "INITIALIZED",
            "image_type": "vanilla",
            "arch": target_arch,
            "translation_layer": default_translation,
            "display_mode": "multi-window",
            "multi_window_enabled": True,
            "fake_wifi_enabled": True,
            "suspend_on_idle": True,
            "system_properties": {
                "ro.hardware.gralloc": "gbm",
                "ro.hardware.egl": "mesa",
                "waydroid.active_apps": "none",
            },
            "installed_apps": {
                "org.lineageos.jelly": {
                    "package_name": "org.lineageos.jelly",
                    "app_name": "Jelly Browser",
                    "activity": "org.lineageos.jelly.MainActivity",
                    "installed_at": datetime.now(timezone.utc).isoformat(),
                    "categories": ["Network", "WebBrowser"],
                    "permissions": ["android.permission.INTERNET"],
                },
                "com.android.calculator2": {
                    "package_name": "com.android.calculator2",
                    "app_name": "Calculator",
                    "activity": "com.android.calculator2.Calculator",
                    "installed_at": datetime.now(timezone.utc).isoformat(),
                    "categories": ["Utility", "Calculator"],
                    "permissions": [],
                },
            },
        }

    def get_status(self):
        """Returns the current Waydroid container and runtime status."""
        return {
            "status": self.config.get("status", "STOPPED"),
            "image_type": self.config.get("image_type", "vanilla"),
            "arch": self.config.get("arch", "x86_64"),
            "translation_layer": self.config.get("translation_layer", "libndk"),
            "display_mode": self.config.get("display_mode", "multi-window"),
            "app_count": len(self.config.get("installed_apps", {})),
        }

    def configure_container(self, image_type=None, translation_layer=None, display_mode=None):
        """Configures container parameters such as image type, ARM translation, and display mode."""
        if image_type:
            if image_type not in VALID_IMAGE_TYPES:
                raise AndroidCompatibilityError(
                    f"Ungueltiger Bildtyp: {image_type} (Zulaessig: {VALID_IMAGE_TYPES})"
                )
            self.config["image_type"] = image_type

        if translation_layer:
            if translation_layer not in VALID_TRANSLATION_LAYERS:
                raise AndroidCompatibilityError(
                    f"Ungueltige Translation-Layer: {translation_layer} (Zulaessig: {VALID_TRANSLATION_LAYERS})"
                )
            self.config["translation_layer"] = translation_layer

        if display_mode:
            if display_mode not in VALID_DISPLAY_MODES:
                raise AndroidCompatibilityError(
                    f"Ungueltiger Anzeigemodus: {display_mode} (Zulaessig: {VALID_DISPLAY_MODES})"
                )
            self.config["display_mode"] = display_mode
            self.config["multi_window_enabled"] = (display_mode == "multi-window")

        self._save_config()
        return self.get_status()

    def generate_init_command(self):
        """Generates the command to initialize or upgrade the Waydroid LXC container."""
        img = self.config.get("image_type", "vanilla")
        cmd_args = ["waydroid", "init"]

        if img == "gapps":
            cmd_args.extend(["-s", "GAPPS"])
        else:
            cmd_args.extend(["-s", "VANILLA"])

        return {
            "action": "init",
            "args": cmd_args,
            "command_string": " ".join(cmd_args),
            "image_type": img,
            "translation_layer": self.config.get("translation_layer"),
        }

    def generate_session_command(self, action="start"):
        """Generates session management commands (start, stop, restart)."""
        valid_actions = ("start", "stop", "restart")
        if action not in valid_actions:
            raise AndroidCompatibilityError(f"Ungueltige Session-Aktion: {action} (Zulaessig: {valid_actions})")

        if action == "start":
            args = ["waydroid", "session", "start"]
        elif action == "stop":
            args = ["waydroid", "session", "stop"]
        else:
            args = ["waydroid", "session", "restart"]

        env = {
            "WAYLAND_DISPLAY": "wayland-0",
            "XDG_SESSION_TYPE": "wayland",
            "WAYDROID_MULTI_WINDOW": "1" if self.config.get("multi_window_enabled", True) else "0",
        }

        return {
            "action": f"session_{action}",
            "args": args,
            "command_string": " ".join(args),
            "environment_variables": env,
        }

    def inspect_apk(self, apk_path):
        """Inspects an APK file archive to extract metadata, package name and architecture hints."""
        p = Path(apk_path)
        if not p.is_file():
            raise AndroidCompatibilityError(f"APK-Datei nicht gefunden: {apk_path}")

        try:
            with zipfile.ZipFile(p, "r") as zf:
                file_list = zf.namelist()
                has_manifest = "AndroidManifest.xml" in file_list
                if not has_manifest:
                    raise AndroidCompatibilityError("Ungueltiges APK-Format: AndroidManifest.xml fehlt.")

                # Architecture detection via lib/ subdirectories
                abis = set()
                for name in file_list:
                    if name.startswith("lib/"):
                        parts = name.split("/")
                        if len(parts) >= 2:
                            abis.add(parts[1])

                # Fallback package name heuristic from filename if manifest is binary XML
                pkg_guess = p.stem.lower().replace("-", "_").replace(" ", "_")
                if not ("." in pkg_guess):
                    pkg_guess = f"com.god.app.{pkg_guess}"

                return {
                    "filename": p.name,
                    "path": str(p.resolve()),
                    "size_bytes": p.stat().st_size,
                    "native_abis": sorted(list(abis)) if abis else ["universal_java"],
                    "package_name_guess": pkg_guess,
                    "needs_arm_translation": any("arm" in abi for abi in abis) and self.config.get("arch") == "x86_64",
                }
        except zipfile.BadZipFile as e:
            raise AndroidCompatibilityError(f"Beschaedigtes APK-Archiv: {e}")

    def register_installed_app(self, package_name, app_name, activity=None, categories=None, permissions=None):
        """Registers an installed Android application into the GOD catalog."""
        if not package_name or not isinstance(package_name, str):
            raise AndroidCompatibilityError("package_name ist erforderlich.")

        app_entry = {
            "package_name": package_name,
            "app_name": app_name or package_name,
            "activity": activity or f"{package_name}.MainActivity",
            "installed_at": datetime.now(timezone.utc).isoformat(),
            "categories": categories or ["Utility"],
            "permissions": permissions or [],
        }

        self.config["installed_apps"][package_name] = app_entry
        self._save_config()
        return app_entry

    def list_apps(self):
        """Returns all registered Android applications."""
        return list(self.config.get("installed_apps", {}).values())

    def generate_install_command(self, apk_path):
        """Generates the command to install an APK into the Waydroid container."""
        inspection = self.inspect_apk(apk_path)
        cmd_args = ["waydroid", "app", "install", str(Path(apk_path).resolve())]

        return {
            "package_name_guess": inspection["package_name_guess"],
            "apk_path": inspection["path"],
            "args": cmd_args,
            "command_string": f'waydroid app install "{inspection["path"]}"',
            "native_abis": inspection["native_abis"],
            "needs_arm_translation": inspection["needs_arm_translation"],
        }

    def generate_launch_command(self, package_name):
        """Generates the launch command for a registered or system Android application."""
        apps = self.config.get("installed_apps", {})
        app = apps.get(package_name, {"package_name": package_name, "app_name": package_name})

        cmd_args = ["waydroid", "app", "launch", package_name]
        env = {
            "WAYLAND_DISPLAY": "wayland-0",
            "XDG_SESSION_TYPE": "wayland",
        }

        return {
            "package_name": package_name,
            "app_name": app.get("app_name", package_name),
            "args": cmd_args,
            "command_string": f"waydroid app launch {package_name}",
            "environment_variables": env,
        }

    def generate_uninstall_command(self, package_name):
        """Generates the command to uninstall an Android application and removes it from catalog."""
        apps = self.config.get("installed_apps", {})
        if package_name in apps:
            del apps[package_name]
            self._save_config()

        cmd_args = ["waydroid", "app", "remove", package_name]
        return {
            "package_name": package_name,
            "args": cmd_args,
            "command_string": f"waydroid app remove {package_name}",
        }

    def export_desktop_shortcut(self, package_name, target_dir=None):
        """Exports a Freedesktop .desktop entry for seamless GOD desktop integration."""
        apps = self.config.get("installed_apps", {})
        if package_name not in apps:
            raise AndroidCompatibilityError(f"App nicht registriert: {package_name}")

        app = apps[package_name]
        out_dir = Path(target_dir) if target_dir else self.apps_dir
        out_dir.mkdir(parents=True, exist_ok=True)

        desktop_file = out_dir / f"waydroid.{package_name}.desktop"
        categories_str = ";".join(app.get("categories", ["Utility"])) + ";"

        content = (
            "[Desktop Entry]\n"
            "Version=1.0\n"
            "Type=Application\n"
            f"Name={app['app_name']} (Android)\n"
            f"Comment=Waydroid Android Application: {package_name}\n"
            f"Exec=waydroid app launch {package_name}\n"
            f"Icon=waydroid-{package_name}\n"
            "Terminal=false\n"
            f"Categories={categories_str}\n"
            "StartupWMClass=Waydroid\n"
            "X-GOD-Subsystem=Android\n"
        )

        desktop_file.write_text(content, encoding="utf-8")
        return {
            "package_name": package_name,
            "desktop_file": str(desktop_file),
            "content": content,
        }


def main():
    parser = argparse.ArgumentParser(
        description="GOD Android Compatibility Manager (Waydroid Engine)"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # status
    subparsers.add_parser("status", help="Get Waydroid container and session status")

    # init
    init_p = subparsers.add_parser("init", help="Generate initialization command")
    init_p.add_argument("--image", choices=["vanilla", "gapps", "microg"], default="vanilla")

    # configure
    conf_p = subparsers.add_parser("configure", help="Configure container parameters")
    conf_p.add_argument("--image", choices=["vanilla", "gapps", "microg"])
    conf_p.add_argument("--translation", choices=["libndk", "libhoudini", "native", "none"])
    conf_p.add_argument("--mode", choices=["multi-window", "full-ui"])

    # list-apps
    subparsers.add_parser("list-apps", help="List installed Android applications")

    # install-apk
    inst_p = subparsers.add_parser("install-apk", help="Generate command to install an APK file")
    inst_p.add_argument("apk", help="Path to APK file")

    # launch-app
    launch_p = subparsers.add_parser("launch-app", help="Generate command to launch an Android app")
    launch_p.add_argument("package", help="Android package name (e.g. org.lineageos.jelly)")

    # remove-app
    remove_p = subparsers.add_parser("remove-app", help="Generate command to uninstall an Android app")
    remove_p.add_argument("package", help="Android package name")

    # export-desktop
    export_p = subparsers.add_parser("export-desktop", help="Generate Freedesktop .desktop file")
    export_p.add_argument("package", help="Android package name")

    args = parser.parse_args()
    mgr = WaydroidManager()

    if args.command == "status":
        print(json.dumps(mgr.get_status(), indent=2))

    elif args.command == "init":
        mgr.configure_container(image_type=args.image)
        print(json.dumps(mgr.generate_init_command(), indent=2))

    elif args.command == "configure":
        print(json.dumps(mgr.configure_container(args.image, args.translation, args.mode), indent=2))

    elif args.command == "list-apps":
        print(json.dumps(mgr.list_apps(), indent=2))

    elif args.command == "install-apk":
        print(json.dumps(mgr.generate_install_command(args.apk), indent=2))

    elif args.command == "launch-app":
        print(json.dumps(mgr.generate_launch_command(args.package), indent=2))

    elif args.command == "remove-app":
        print(json.dumps(mgr.generate_uninstall_command(args.package), indent=2))

    elif args.command == "export-desktop":
        print(json.dumps(mgr.export_desktop_shortcut(args.package), indent=2))


if __name__ == "__main__":
    main()

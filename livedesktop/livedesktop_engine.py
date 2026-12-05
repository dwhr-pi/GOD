#!/usr/bin/env python3
"""SOURCE BUILD: GOD LiveDesktop & Screensaver Engine (Phase 6).

Orchestrates animated desktop backgrounds (Video loops, HTML5/WebGL particle canvas),
dynamic resource throttling (Eco-Mode & Pause on Fullscreen), and security-decoupled
screensaver management.
"""
import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

LIVEDESKTOP_DIR = Path(__file__).resolve().parent
REPO_ROOT = LIVEDESKTOP_DIR.parent
PRESETS_DIR = LIVEDESKTOP_DIR / "presets"
CONFIG_FILE = REPO_ROOT / "dist" / "livedesktop" / "livedesktop_state.json"

VALID_WALLPAPER_MODES = ("static", "video", "webgl_canvas", "screensaver")


class LiveDesktopError(Exception):
    """Base exception for LiveDesktop errors."""


class LiveDesktopEngine:
    def __init__(self, config_file=None, presets_dir=None):
        self.config_file = Path(config_file) if config_file else CONFIG_FILE
        self.presets_dir = Path(presets_dir) if presets_dir else PRESETS_DIR
        self.config_file.parent.mkdir(parents=True, exist_ok=True)
        self.presets_dir.mkdir(parents=True, exist_ok=True)

        self.state = self._load_state()

    def _load_state(self):
        if self.config_file.is_file():
            try:
                return json.loads(self.config_file.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                return {}
        return self._create_default_state()

    def _save_state(self):
        self.config_file.parent.mkdir(parents=True, exist_ok=True)
        self.config_file.write_text(json.dumps(self.state, indent=2), encoding="utf-8")

    def _create_default_state(self):
        return {
            "mode": "webgl_canvas",
            "active_preset": "black_gold_universe",
            "preset_path": str(self.presets_dir / "black_gold_universe.html"),
            "resource_management": {
                "eco_mode_enabled": False,
                "target_fps": 60,
                "pause_on_fullscreen": True,
                "is_fullscreen_app_active": False,
                "effective_state": "running",
            },
            "screensaver": {
                "enabled": True,
                "idle_timeout_min": 10,
                "lock_on_resume": True,
                "isolated_process": True,
                "auth_backend": "pam_system_auth",
            },
        }

    def set_wallpaper_mode(self, mode, preset_name=None, custom_path=None):
        if mode not in VALID_WALLPAPER_MODES:
            raise LiveDesktopError(f"Invalid mode: '{mode}'. Allowed: {VALID_WALLPAPER_MODES}")

        self.state["mode"] = mode
        if preset_name:
            self.state["active_preset"] = preset_name
            preset_file = self.presets_dir / f"{preset_name}.html"
            if preset_file.is_file():
                self.state["preset_path"] = str(preset_file)
        if custom_path:
            self.state["preset_path"] = str(custom_path)

        self._save_state()
        return self.state

    def set_eco_mode(self, enabled=True, target_fps=15):
        """Enable energy saving mode reducing frame rates."""
        rm = self.state["resource_management"]
        rm["eco_mode_enabled"] = bool(enabled)
        rm["target_fps"] = int(target_fps) if enabled else 60
        self._update_effective_state()
        self._save_state()
        return rm

    def set_pause_on_fullscreen(self, enabled=True):
        """Configure whether live backgrounds automatically freeze when games or videos run full screen."""
        self.state["resource_management"]["pause_on_fullscreen"] = bool(enabled)
        self._save_state()
        return self.state["resource_management"]

    def notify_window_event(self, has_fullscreen_app):
        """Simulate or handle compositor notification about active fullscreen applications."""
        rm = self.state["resource_management"]
        rm["is_fullscreen_app_active"] = bool(has_fullscreen_app)
        self._update_effective_state()
        self._save_state()
        return rm["effective_state"]

    def _update_effective_state(self):
        rm = self.state["resource_management"]
        if rm["pause_on_fullscreen"] and rm["is_fullscreen_app_active"]:
            rm["effective_state"] = "paused"
        elif rm["eco_mode_enabled"]:
            rm["effective_state"] = f"eco_throttled_{rm['target_fps']}fps"
        else:
            rm["effective_state"] = "running"

    def configure_screensaver(self, enabled=True, timeout_min=10, lock_on_resume=True):
        """Configure security-hardened screensaver decoupled from PAM lockscreen."""
        sc = self.state["screensaver"]
        sc["enabled"] = bool(enabled)
        sc["idle_timeout_min"] = max(1, int(timeout_min))
        sc["lock_on_resume"] = bool(lock_on_resume)
        self._save_state()
        return sc

    def trigger_screensaver_unlock_sequence(self):
        """Enforces security policy: screensaver exits into secure system auth dialog."""
        sc = self.state["screensaver"]
        if not sc["enabled"]:
            return {"action": "none", "reason": "screensaver_disabled"}

        if sc["lock_on_resume"]:
            return {
                "action": "lockscreen_prompt",
                "auth_module": sc["auth_backend"],
                "security_status": "LOCKED",
            }
        return {"action": "direct_resume", "security_status": "UNLOCKED"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command")

    # status
    subparsers.add_parser("status", help="Show LiveDesktop status")

    # mode
    p_mode = subparsers.add_parser("mode", help="Set wallpaper mode")
    p_mode.add_argument("mode", choices=VALID_WALLPAPER_MODES, help="Wallpaper mode")
    p_mode.add_argument("--preset", help="Preset name")

    # eco
    p_eco = subparsers.add_parser("eco", help="Configure Eco-Mode")
    p_eco.add_argument("--enable", action="store_true", default=False, help="Enable eco mode")
    p_eco.add_argument("--fps", type=int, default=15, help="Target FPS for eco mode")

    # fullscreen
    p_fs = subparsers.add_parser("notify-fullscreen", help="Notify fullscreen app state")
    p_fs.add_argument("state", choices=["true", "false"], help="Fullscreen state")

    args = parser.parse_args()

    engine = LiveDesktopEngine()

    if args.command == "status" or not args.command:
        print(json.dumps(engine.state, indent=2))
        return 0
    elif args.command == "mode":
        res = engine.set_wallpaper_mode(args.mode, preset_name=args.preset)
        print(f"Mode set to: {res['mode']} (Preset: {res['active_preset']})")
        return 0
    elif args.command == "eco":
        res = engine.set_eco_mode(enabled=args.enable, target_fps=args.fps)
        print(f"Eco mode: {res['eco_mode_enabled']} (Effective state: {res['effective_state']})")
        return 0
    elif args.command == "notify-fullscreen":
        is_fs = args.state.lower() == "true"
        state = engine.notify_window_event(is_fs)
        print(f"Effective rendering state: {state}")
        return 0

    return 0


if __name__ == "__main__":
    sys.exit(main())

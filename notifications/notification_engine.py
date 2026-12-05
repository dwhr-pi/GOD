#!/usr/bin/env python3
"""SOURCE BUILD: GOD Notification Engine (Phase 6).

Unified notification center featuring DND (Do Not Disturb) mode with critical bypasses,
lockscreen privacy filtering, quick actions, history tracking, and accessibility signals.
"""
import argparse
import json
import os
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

NOTIFICATIONS_DIR = Path(__file__).resolve().parent
REPO_ROOT = NOTIFICATIONS_DIR.parent
CONFIG_DIR = REPO_ROOT / "dist" / "notifications"

VALID_PRIORITIES = ("LOW", "NORMAL", "CRITICAL")
VALID_STATUSES = ("unread", "read", "dismissed")


class NotificationError(Exception):
    """Base exception for notification errors."""


class NotificationEngine:
    def __init__(self, history_file=None, config_file=None):
        self.history_file = Path(history_file) if history_file else (CONFIG_DIR / "history.json")
        self.config_file = Path(config_file) if config_file else (CONFIG_DIR / "config.json")
        self.history_file.parent.mkdir(parents=True, exist_ok=True)
        self.config_file.parent.mkdir(parents=True, exist_ok=True)

        self.config = self._load_config()
        self.history = self._load_history()

    def _default_config(self):
        return {
            "dnd_enabled": False,
            "dnd_allow_critical": True,
            "lockscreen_privacy": True,
            "max_history": 100,
        }

    def _load_config(self):
        defaults = self._default_config()
        if self.config_file.is_file():
            try:
                loaded = json.loads(self.config_file.read_text(encoding="utf-8"))
                if isinstance(loaded, dict):
                    for k, v in defaults.items():
                        if k not in loaded:
                            loaded[k] = v
                    return loaded
            except (json.JSONDecodeError, OSError):
                pass

        # If the target config file does not exist, create the defaults automatically
        try:
            self.config_file.write_text(json.dumps(defaults, indent=2), encoding="utf-8")
        except OSError:
            pass
        return defaults

    def _save_config(self):
        self.config_file.parent.mkdir(parents=True, exist_ok=True)
        self.config_file.write_text(json.dumps(self.config, indent=2), encoding="utf-8")

    def _load_history(self):
        if self.history_file.is_file():
            try:
                return json.loads(self.history_file.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                return []
        return []

    def _save_history(self):
        self.history_file.parent.mkdir(parents=True, exist_ok=True)
        self.history_file.write_text(json.dumps(self.history, indent=2), encoding="utf-8")

    def set_dnd_mode(self, enabled=True, allow_critical=True):
        """Set Do-Not-Disturb state."""
        self.config["dnd_enabled"] = bool(enabled)
        self.config["dnd_allow_critical"] = bool(allow_critical)
        self._save_config()
        return self.config

    def set_lockscreen_privacy(self, enabled=True):
        """Toggle redaction of sensitive message text on lockscreen."""
        self.config["lockscreen_privacy"] = bool(enabled)
        self._save_config()
        return self.config

    def post_notification(self, title, message, app_id="system", priority="NORMAL", actions=None):
        """Create and dispatch a new system notification."""
        if not title or not str(title).strip():
            raise ValueError("Notification title cannot be empty.")
        if not message or not str(message).strip():
            raise ValueError("Notification message cannot be empty.")

        if priority is None:
            p = "NORMAL"
        else:
            p = str(priority).upper()

        if p not in VALID_PRIORITIES:
            raise NotificationError(f"Invalid priority '{priority}'. Allowed: {VALID_PRIORITIES}")

        notif_id = str(uuid.uuid4())[:8]
        timestamp = datetime.now(timezone.utc).isoformat()

        # DND evaluation: suppress popup if DND active unless priority is CRITICAL
        suppress_popup = False
        if self.config.get("dnd_enabled", False):
            if p == "CRITICAL" and self.config.get("dnd_allow_critical", True):
                suppress_popup = False
            else:
                suppress_popup = True

        entry = {
            "id": notif_id,
            "app_id": app_id,
            "title": title,
            "message": message,
            "priority": p,
            "timestamp": timestamp,
            "actions": actions or [],
            "status": "unread",
            "suppressed_by_dnd": suppress_popup,
        }

        # Insert new entry at the end of the internal history list
        self.history.append(entry)
        # Enforce max history limit (keep only the most recent max_history items)
        max_h = self.config.get("max_history", 100)
        if max_h > 0:
            self.history = self.history[-max_h:]
        self._save_history()

        return entry

    def get_display_notification(self, notif_id, is_lockscreen=False):
        """Retrieve notification formatted for display with privacy redaction on lockscreen."""
        entry = next((n for n in self.history if n["id"] == notif_id), None)
        if not entry:
            raise NotificationError(f"Notification '{notif_id}' not found.")

        display_item = dict(entry)
        if is_lockscreen and self.config.get("lockscreen_privacy", True):
            display_item["message"] = "Inhalt auf Sperrbildschirm ausgeblendet (Datenschutz)"
            display_item["is_redacted"] = True
        else:
            display_item["is_redacted"] = False

        return display_item

    def execute_action(self, notif_id, action_id):
        """Execute a quick action registered on a notification."""
        entry = next((n for n in self.history if n["id"] == notif_id), None)
        if not entry:
            raise NotificationError(f"Notification '{notif_id}' not found.")

        act = next((a for a in entry.get("actions", []) if a["id"] == action_id), None)
        if not act:
            raise NotificationError(f"Action '{action_id}' not found on notification '{notif_id}'.")

        entry["status"] = "read"
        self._save_history()
        return {
            "status": "EXECUTED",
            "notif_id": notif_id,
            "action_id": action_id,
            "action_title": act.get("title", ""),
        }

    def dismiss_notification(self, notif_id):
        entry = next((n for n in self.history if n["id"] == notif_id), None)
        if not entry:
            raise NotificationError(f"Notification '{notif_id}' not found.")
        entry["status"] = "dismissed"
        self._save_history()
        return True

    def clear_all(self):
        for entry in self.history:
            entry["status"] = "dismissed"
        self._save_history()
        return True

    def get_history(self, limit=50, filter_status=None):
        res = list(reversed(self.history))
        if filter_status:
            res = [n for n in res if n["status"] == filter_status]
        return res[:limit]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command")

    # post
    p_post = subparsers.add_parser("post", help="Post notification")
    p_post.add_argument("title", help="Notification title")
    p_post.add_argument("message", help="Notification message")
    p_post.add_argument("--app", default="system", help="App ID")
    p_post.add_argument("--priority", choices=["LOW", "NORMAL", "CRITICAL"], default="NORMAL", help="Priority")

    # list
    subparsers.add_parser("list", help="List notification history")

    # dnd
    p_dnd = subparsers.add_parser("dnd", help="Configure Do-Not-Disturb")
    p_dnd.add_argument("state", choices=["on", "off"], help="DND state")

    args = parser.parse_args()

    engine = NotificationEngine()

    if args.command == "post":
        res = engine.post_notification(args.title, args.message, app_id=args.app, priority=args.priority)
        print(f"Posted notification [{res['id']}]: {res['title']} (DND Suppressed: {res['suppressed_by_dnd']})")
        return 0
    elif args.command == "list" or not args.command:
        history = engine.get_history()
        print(json.dumps(history, indent=2))
        return 0
    elif args.command == "dnd":
        res = engine.set_dnd_mode(enabled=(args.state == "on"))
        print(f"DND mode: {res['dnd_enabled']}")
        return 0

    return 0


if __name__ == "__main__":
    sys.exit(main())

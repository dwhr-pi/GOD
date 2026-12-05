#!/usr/bin/env python3
"""SOURCE BUILD: GOD Desktop Organizer & Dock Engine (Phase 6).

Open-source desktop group management (Fences-analog containerization) and
customizable Dock (ObjectDock-analog quick-launch) styled with the GOD
Black & Gold Universe design language.
"""
import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

DESKTOP_DIR = Path(__file__).resolve().parent
REPO_ROOT = DESKTOP_DIR.parent
CONFIG_DIR = REPO_ROOT / "dist" / "desktop-config"

VALID_SORT_RULES = ("name", "type", "date", "custom")
VALID_DOCK_POSITIONS = ("bottom", "top", "left", "right")


class OrganizerError(Exception):
    """Base exception for Desktop Organizer errors."""


class DesktopOrganizer:
    def __init__(self, config_file=None):
        self.config_file = Path(config_file) if config_file else (CONFIG_DIR / "fences_groups.json")
        self.config_file.parent.mkdir(parents=True, exist_ok=True)
        self.groups = self._load_groups()
        self.all_visible = True

    def _load_groups(self):
        if self.config_file.is_file():
            try:
                return json.loads(self.config_file.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                return {}
        return self._create_default_groups()

    def _save_groups(self):
        self.config_file.parent.mkdir(parents=True, exist_ok=True)
        self.config_file.write_text(json.dumps(self.groups, indent=2), encoding="utf-8")

    def _create_default_groups(self):
        """Initial reference container groups."""
        return {
            "group-apps": {
                "id": "group-apps",
                "title": "System-Werkzeuge",
                "x": 40,
                "y": 60,
                "width": 260,
                "height": 220,
                "is_rolled_up": False,
                "sort_rule": "name",
                "items": [
                    {"id": "app-control-center", "name": "Control Center", "type": "system", "icon": "cc_gold"},
                    {"id": "app-appstore", "name": "GOD AppStore", "type": "system", "icon": "store_gold"},
                    {"id": "app-terminal", "name": "Terminal", "type": "terminal", "icon": "term_white"},
                ],
            },
            "group-docs": {
                "id": "group-docs",
                "title": "Dokumente & Projekte",
                "x": 40,
                "y": 320,
                "width": 260,
                "height": 200,
                "is_rolled_up": False,
                "sort_rule": "type",
                "items": [
                    {"id": "doc-readme", "name": "README.md", "type": "markdown", "icon": "doc_file"},
                    {"id": "doc-arch", "name": "Architektur.pdf", "type": "pdf", "icon": "pdf_file"},
                ],
            },
        }

    def create_group(self, group_id, title, x=100, y=100, width=280, height=220, sort_rule="name"):
        if group_id in self.groups:
            raise OrganizerError(f"Group '{group_id}' already exists.")
        if sort_rule not in VALID_SORT_RULES:
            raise OrganizerError(f"Invalid sort rule: '{sort_rule}'. Allowed: {VALID_SORT_RULES}")

        self.groups[group_id] = {
            "id": group_id,
            "title": title,
            "x": int(x),
            "y": int(y),
            "width": int(width),
            "height": int(height),
            "is_rolled_up": False,
            "sort_rule": sort_rule,
            "items": [],
        }
        self._save_groups()
        return self.groups[group_id]

    def delete_group(self, group_id):
        if group_id not in self.groups:
            raise OrganizerError(f"Group '{group_id}' not found.")
        del self.groups[group_id]
        self._save_groups()
        return True

    def add_item_to_group(self, group_id, item):
        if group_id not in self.groups:
            raise OrganizerError(f"Group '{group_id}' not found.")
        for required in ("id", "name", "type"):
            if required not in item:
                raise OrganizerError(f"Item missing required field: '{required}'")

        # Avoid duplicate IDs in same group
        self.groups[group_id]["items"] = [i for i in self.groups[group_id]["items"] if i["id"] != item["id"]]
        self.groups[group_id]["items"].append(item)
        self.auto_sort_group(group_id)
        self._save_groups()
        return self.groups[group_id]["items"]

    def remove_item_from_group(self, group_id, item_id):
        if group_id not in self.groups:
            raise OrganizerError(f"Group '{group_id}' not found.")
        self.groups[group_id]["items"] = [i for i in self.groups[group_id]["items"] if i["id"] != item_id]
        self._save_groups()
        return True

    def toggle_rollup(self, group_id):
        """Toggle Roll-up (collapse container to titlebar only)."""
        if group_id not in self.groups:
            raise OrganizerError(f"Group '{group_id}' not found.")
        current = self.groups[group_id].get("is_rolled_up", False)
        self.groups[group_id]["is_rolled_up"] = not current
        self._save_groups()
        return self.groups[group_id]["is_rolled_up"]

    def toggle_desktop_visibility(self):
        """Toggle global visibility of all desktop groups (double-click simulation)."""
        self.all_visible = not self.all_visible
        return self.all_visible

    def auto_sort_group(self, group_id):
        """Sort items in group according to group's sort_rule."""
        if group_id not in self.groups:
            raise OrganizerError(f"Group '{group_id}' not found.")
        rule = self.groups[group_id].get("sort_rule", "name")

        if rule == "name":
            self.groups[group_id]["items"].sort(key=lambda x: x.get("name", "").lower())
        elif rule == "type":
            self.groups[group_id]["items"].sort(key=lambda x: (x.get("type", "").lower(), x.get("name", "").lower()))
        self._save_groups()
        return self.groups[group_id]["items"]


class DockEngine:
    def __init__(self, config_file=None):
        self.config_file = Path(config_file) if config_file else (CONFIG_DIR / "dock_config.json")
        self.config_file.parent.mkdir(parents=True, exist_ok=True)
        self.dock = self._load_dock()

    def _load_dock(self):
        if self.config_file.is_file():
            try:
                return json.loads(self.config_file.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                return {}
        return self._create_default_dock()

    def _save_dock(self):
        self.config_file.parent.mkdir(parents=True, exist_ok=True)
        self.config_file.write_text(json.dumps(self.dock, indent=2), encoding="utf-8")

    def _create_default_dock(self):
        return {
            "position": "bottom",
            "icon_size_px": 48,
            "hover_zoom_px": 64,
            "autohide": False,
            "pinned_apps": [
                {"id": "god-control-center", "name": "Control Center", "exec": "god-control-center", "icon": "cc_icon"},
                {"id": "god-appstore", "name": "AppStore", "exec": "god-appstore", "icon": "store_icon"},
                {"id": "god-files", "name": "Dateimanager", "exec": "god-files", "icon": "folder_icon"},
                {"id": "god-terminal", "name": "Terminal", "exec": "god-terminal", "icon": "term_icon"},
            ],
            "running_indicators": [],
        }

    def pin_app(self, app_id, name, exec_cmd, icon=None):
        self.dock["pinned_apps"] = [a for a in self.dock.get("pinned_apps", []) if a["id"] != app_id]
        self.dock["pinned_apps"].append({
            "id": app_id,
            "name": name,
            "exec": exec_cmd,
            "icon": icon or "app_default",
        })
        self._save_dock()
        return self.dock["pinned_apps"]

    def unpin_app(self, app_id):
        self.dock["pinned_apps"] = [a for a in self.dock.get("pinned_apps", []) if a["id"] != app_id]
        self._save_dock()
        return True

    def set_position(self, position):
        if position not in VALID_DOCK_POSITIONS:
            raise OrganizerError(f"Invalid dock position: '{position}'. Allowed: {VALID_DOCK_POSITIONS}")
        self.dock["position"] = position
        self._save_dock()
        return self.dock["position"]

    def update_running_apps(self, running_app_ids):
        """Update indicators for running applications."""
        self.dock["running_indicators"] = list(set(running_app_ids))
        self._save_dock()
        return self.dock["running_indicators"]


def export_desktop_css(organizer, dock):
    """Generate Black & Gold Universe styling for Fences containers and the Dock."""
    css = [
        "/* --- GOD Desktop Organizer & Dock Stylesheet (Black & Gold Universe) --- */",
        ".god-fence-container {",
        "  background: rgba(23, 23, 23, 0.88);",
        "  border: 1px solid rgba(255, 121, 0, 0.6);",
        "  border-radius: 8px;",
        "  backdrop-filter: blur(14px);",
        "  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.8);",
        "}",
        ".god-fence-titlebar {",
        "  background: rgba(5, 5, 5, 0.95);",
        "  color: #D4AF37;",
        "  font-weight: bold;",
        "  border-bottom: 1px solid #D4AF37;",
        "  padding: 6px 12px;",
        "  cursor: pointer;",
        "}",
        ".god-fence-rollup {",
        "  height: 32px !important;",
        "  overflow: hidden;",
        "}",
        "",
        "/* Dock Styling with Gold Highlight Glow */",
        f".god-dock-{dock.dock.get('position', 'bottom')} {{",
        "  background: rgba(5, 5, 5, 0.92);",
        "  border: 2px solid #D4AF37;",
        "  border-radius: 12px;",
        "  backdrop-filter: blur(16px);",
        "}",
        ".god-dock-icon {",
        f"  width: {dock.dock.get('icon_size_px', 48)}px;",
        f"  height: {dock.dock.get('icon_size_px', 48)}px;",
        "  transition: transform 0.15s ease, filter 0.15s ease;",
        "}",
        ".god-dock-icon:hover {",
        f"  transform: scale({dock.dock.get('hover_zoom_px', 64) / dock.dock.get('icon_size_px', 48):.2f});",
        "  filter: drop-shadow(0 0 8px #FF7900);",
        "}",
        ".god-dock-indicator {",
        "  width: 5px;",
        "  height: 5px;",
        "  border-radius: 50%;",
        "  background-color: #D4AF37;",
        "}",
    ]
    return "\n".join(css) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command")

    # fences
    p_fences = subparsers.add_parser("fences", help="Desktop Organizer Groups")
    p_fences.add_argument("action", choices=["list", "create", "delete", "rollup"], help="Fences action")
    p_fences.add_argument("--id", help="Group ID")
    p_fences.add_argument("--title", help="Group title")

    # dock
    p_dock = subparsers.add_parser("dock", help="Dock Management")
    p_dock.add_argument("action", choices=["show", "pin", "unpin", "position"], help="Dock action")
    p_dock.add_argument("--id", help="App ID")
    p_dock.add_argument("--name", help="App Name")
    p_dock.add_argument("--exec", dest="exec_cmd", help="App Execution Command")
    p_dock.add_argument("--pos", choices=VALID_DOCK_POSITIONS, help="Dock position")

    # css
    subparsers.add_parser("css", help="Print desktop CSS stylesheet")

    args = parser.parse_args()

    org = DesktopOrganizer()
    dock = DockEngine()

    if args.command == "fences" or not args.command:
        if getattr(args, "action", "list") == "list":
            print(json.dumps(org.groups, indent=2))
        elif args.action == "create":
            res = org.create_group(args.id, args.title or args.id)
            print(f"Created group: {res['title']}")
        elif args.action == "delete":
            org.delete_group(args.id)
            print(f"Deleted group: {args.id}")
        elif args.action == "rollup":
            state = org.toggle_rollup(args.id)
            print(f"Group {args.id} rollup state: {state}")
        return 0
    elif args.command == "dock":
        if args.action == "show":
            print(json.dumps(dock.dock, indent=2))
        elif args.action == "pin":
            dock.pin_app(args.id, args.name or args.id, args.exec_cmd or args.id)
            print(f"Pinned app: {args.id}")
        elif args.action == "unpin":
            dock.unpin_app(args.id)
            print(f"Unpinned app: {args.id}")
        elif args.action == "position":
            dock.set_position(args.pos)
            print(f"Dock position set to: {args.pos}")
        return 0
    elif args.command == "css":
        print(export_desktop_css(org, dock))
        return 0

    return 0


if __name__ == "__main__":
    sys.exit(main())

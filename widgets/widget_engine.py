#!/usr/bin/env python3
"""SOURCE BUILD: GOD Widget Engine (Phase 6).

Modular desktop and sidebar widget system displaying live system telemetry (CPU, RAM,
Storage, Clock) styled in the GOD Black & Gold Universe visual language.
"""
import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

WIDGETS_DIR = Path(__file__).resolve().parent
REPO_ROOT = WIDGETS_DIR.parent
CONFIG_DIR = REPO_ROOT / "dist" / "widgets"

VALID_WIDGET_TYPES = ("cpu", "ram", "storage", "clock", "custom_notes")


class WidgetError(Exception):
    """Base exception for widget operations."""


class WidgetEngine:
    def __init__(self, config_file=None):
        self.config_file = Path(config_file) if config_file else (CONFIG_DIR / "widgets.json")
        self.config_file.parent.mkdir(parents=True, exist_ok=True)
        self.widgets = self._load_widgets()

    def _load_widgets(self):
        if self.config_file.is_file():
            try:
                return json.loads(self.config_file.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                return {}
        return self._create_default_widgets()

    def _save_widgets(self):
        self.config_file.parent.mkdir(parents=True, exist_ok=True)
        self.config_file.write_text(json.dumps(self.widgets, indent=2), encoding="utf-8")

    def _create_default_widgets(self):
        return {
            "widget-cpu": {
                "id": "widget-cpu",
                "type": "cpu",
                "title": "CPU Monitor",
                "x": 1600,
                "y": 60,
                "width": 240,
                "height": 140,
                "visible": True,
                "refresh_interval_sec": 2,
                "telemetry": {"usage_pct": 14, "cores": 16, "freq_mhz": 3800},
            },
            "widget-ram": {
                "id": "widget-ram",
                "type": "ram",
                "title": "RAM Auslastung",
                "x": 1600,
                "y": 220,
                "width": 240,
                "height": 140,
                "visible": True,
                "refresh_interval_sec": 3,
                "telemetry": {"used_gib": 4.8, "total_gib": 16.0, "usage_pct": 30},
            },
            "widget-storage": {
                "id": "widget-storage",
                "type": "storage",
                "title": "Datenträger",
                "x": 1600,
                "y": 380,
                "width": 240,
                "height": 140,
                "visible": True,
                "refresh_interval_sec": 10,
                "telemetry": {"free_gib": 420.5, "total_gib": 500.0, "usage_pct": 16},
            },
            "widget-clock": {
                "id": "widget-clock",
                "type": "clock",
                "title": "GOD Systemzeit",
                "x": 1600,
                "y": 540,
                "width": 240,
                "height": 110,
                "visible": True,
                "refresh_interval_sec": 1,
                "telemetry": {"timezone": "UTC", "format": "24h"},
            },
        }

    def add_widget(self, widget_id, wtype, title, x=100, y=100, width=240, height=140):
        if widget_id in self.widgets:
            raise WidgetError(f"Widget '{widget_id}' already exists.")
        if wtype not in VALID_WIDGET_TYPES:
            raise WidgetError(f"Invalid widget type '{wtype}'. Allowed: {VALID_WIDGET_TYPES}")

        self.widgets[widget_id] = {
            "id": widget_id,
            "type": wtype,
            "title": title,
            "x": int(x),
            "y": int(y),
            "width": int(width),
            "height": int(height),
            "visible": True,
            "refresh_interval_sec": 2,
            "telemetry": {},
        }
        self._save_widgets()
        return self.widgets[widget_id]

    def remove_widget(self, widget_id):
        if widget_id not in self.widgets:
            raise WidgetError(f"Widget '{widget_id}' not found.")
        del self.widgets[widget_id]
        self._save_widgets()
        return True

    def update_telemetry(self, widget_id, telemetry_data):
        """Update telemetry metric data inside a widget."""
        if widget_id not in self.widgets:
            raise WidgetError(f"Widget '{widget_id}' not found.")
        if not isinstance(telemetry_data, dict):
            raise WidgetError("Telemetry data must be a dictionary.")

        self.widgets[widget_id]["telemetry"].update(telemetry_data)
        self._save_widgets()
        return self.widgets[widget_id]["telemetry"]

    def set_visibility(self, widget_id, visible):
        if widget_id not in self.widgets:
            raise WidgetError(f"Widget '{widget_id}' not found.")
        self.widgets[widget_id]["visible"] = bool(visible)
        self._save_widgets()
        return self.widgets[widget_id]["visible"]

    def export_widgets_css(self):
        """Generate Black & Gold Universe styling for desktop widgets."""
        css = [
            "/* --- GOD Desktop Widgets Stylesheet (Black & Gold Universe) --- */",
            ".god-widget-container {",
            "  background: rgba(23, 23, 23, 0.88);",
            "  border: 1px solid rgba(212, 175, 55, 0.5);",
            "  border-radius: 8px;",
            "  backdrop-filter: blur(14px);",
            "  box-shadow: 0 4px 14px rgba(0, 0, 0, 0.85);",
            "  padding: 12px;",
            "  color: #E5E5E5;",
            "}",
            ".god-widget-header {",
            "  color: #D4AF37;",
            "  font-weight: bold;",
            "  font-size: 13px;",
            "  border-bottom: 1px solid rgba(255, 121, 0, 0.4);",
            "  margin-bottom: 8px;",
            "  padding-bottom: 4px;",
            "}",
            ".god-widget-metric-bar {",
            "  background: #050505;",
            "  border-radius: 4px;",
            "  height: 8px;",
            "  overflow: hidden;",
            "  margin: 6px 0;",
            "}",
            ".god-widget-metric-fill {",
            "  background: linear-gradient(90deg, #D4AF37, #FF7900);",
            "  height: 100%;",
            "}",
            ".god-widget-value {",
            "  color: #FFFFFF;",
            "  font-weight: bold;",
            "  font-size: 16px;",
            "}",
        ]
        return "\n".join(css) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command")

    # list
    subparsers.add_parser("list", help="List all widgets")

    # add
    p_add = subparsers.add_parser("add", help="Add widget")
    p_add.add_argument("id", help="Widget ID")
    p_add.add_argument("type", choices=VALID_WIDGET_TYPES, help="Widget type")
    p_add.add_argument("title", help="Widget title")

    # remove
    p_rem = subparsers.add_parser("remove", help="Remove widget")
    p_rem.add_argument("id", help="Widget ID")

    # css
    subparsers.add_parser("css", help="Print widget CSS stylesheet")

    args = parser.parse_args()

    engine = WidgetEngine()

    if args.command == "list" or not args.command:
        print(json.dumps(engine.widgets, indent=2))
        return 0
    elif args.command == "add":
        w = engine.add_widget(args.id, args.type, args.title)
        print(f"Added widget: {w['id']} ({w['title']})")
        return 0
    elif args.command == "remove":
        engine.remove_widget(args.id)
        print(f"Removed widget: {args.id}")
        return 0
    elif args.command == "css":
        print(engine.export_widgets_css())
        return 0

    return 0


if __name__ == "__main__":
    sys.exit(main())

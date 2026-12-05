#!/usr/bin/env python3
"""SOURCE BUILD: GOD Appearance Engine & Theme SDK (Phase 6).

Manages desktop themes (.godtheme), dynamic color palettes via the Control Center API,
CSS/stylesheet generation, and the signature 'GOD Black & Gold Universe' reference design.
"""
import argparse
import json
import os
import re
import shutil
import sys
import tarfile
from datetime import datetime, timezone
from pathlib import Path

APPEARANCE_DIR = Path(__file__).resolve().parent
REPO_ROOT = APPEARANCE_DIR.parent
THEMES_DIR = APPEARANCE_DIR / "themes"
DIST_APPEARANCE = REPO_ROOT / "dist" / "appearance"

# 7 Mandatory reference colors for GOD identity
REQUIRED_COLORS = (
    "background",
    "surface",
    "accent",
    "highlight",
    "space_blue",
    "text",
    "text_highlight",
)

HEX_COLOR_REGEX = re.compile(r"^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")


class ThemeValidationError(Exception):
    """Raised when a theme fails structural or format validation."""


def validate_hex_color(hex_str):
    """Validate that hex_str matches #RGB or #RRGGBB."""
    if not isinstance(hex_str, str) or not HEX_COLOR_REGEX.match(hex_str):
        raise ThemeValidationError(f"Invalid HEX color code: '{hex_str}' (expected #RRGGBB or #RGB)")
    return hex_str.upper()


def validate_theme_dict(theme_data):
    """Validate completeness and schema of a theme dictionary."""
    if not isinstance(theme_data, dict):
        raise ThemeValidationError("Theme data must be a JSON dictionary.")

    for field in ("theme_id", "name", "version", "colors"):
        if field not in theme_data:
            raise ThemeValidationError(f"Missing required theme field: '{field}'")

    colors = theme_data.get("colors", {})
    for cname in REQUIRED_COLORS:
        if cname not in colors:
            raise ThemeValidationError(f"Theme '{theme_data['theme_id']}' missing mandatory color '{cname}'")
        validate_hex_color(colors[cname])

    return True


class AppearanceEngine:
    def __init__(self, themes_dir=None, state_file=None):
        self.themes_dir = Path(themes_dir) if themes_dir else THEMES_DIR
        self.state_file = Path(state_file) if state_file else (DIST_APPEARANCE / "active_theme.json")
        self.themes_dir.mkdir(parents=True, exist_ok=True)
        self.state_file.parent.mkdir(parents=True, exist_ok=True)

        self.active_theme = self._load_or_init_active_theme()

    def _load_or_init_active_theme(self):
        if self.state_file.is_file():
            try:
                data = json.loads(self.state_file.read_text(encoding="utf-8"))
                validate_theme_dict(data)
                return data
            except Exception:
                pass

        # Load default signature theme: Black & Gold Universe
        sig_path = self.themes_dir / "black-gold-universe" / "theme.json"
        if sig_path.is_file():
            data = json.loads(sig_path.read_text(encoding="utf-8"))
            validate_theme_dict(data)
            self._save_state(data)
            return data

        # Fallback inline signature theme
        fallback = {
            "theme_id": "god-black-gold-universe",
            "name": "GOD Black & Gold Universe",
            "version": "1.0.0",
            "colors": {
                "background": "#050505",
                "surface": "#171717",
                "accent": "#FF7900",
                "highlight": "#D4AF37",
                "space_blue": "#003B80",
                "text": "#E5E5E5",
                "text_highlight": "#FFFFFF",
            },
        }
        self._save_state(fallback)
        return fallback

    def _save_state(self, theme_data):
        self.state_file.parent.mkdir(parents=True, exist_ok=True)
        self.state_file.write_text(json.dumps(theme_data, indent=2), encoding="utf-8")

    def get_colors(self):
        """Return the active theme color palette."""
        return dict(self.active_theme["colors"])

    def set_color(self, color_key, hex_value):
        """Modify an individual color in the active palette (Control Center API)."""
        if color_key not in REQUIRED_COLORS:
            raise ThemeValidationError(f"Unknown color key '{color_key}'. Allowed: {REQUIRED_COLORS}")
        valid_hex = validate_hex_color(hex_value)
        self.active_theme["colors"][color_key] = valid_hex
        self._save_state(self.active_theme)
        return self.active_theme["colors"]

    def reset_colors(self):
        """Reset palette to active theme original defaults."""
        theme_id = self.active_theme.get("theme_id", "god-black-gold-universe")
        orig_file = self.themes_dir / "black-gold-universe" / "theme.json"
        if orig_file.is_file():
            orig = json.loads(orig_file.read_text(encoding="utf-8"))
            self.active_theme["colors"] = orig["colors"]
            self._save_state(self.active_theme)
        return self.active_theme["colors"]

    def apply_theme(self, theme_input):
        """Apply theme from dictionary, path, or theme_id."""
        if isinstance(theme_input, dict):
            theme_data = theme_input
        else:
            p = Path(theme_input)
            if p.is_file() and p.name.endswith(".godtheme"):
                # Extract godtheme tarball
                with tarfile.open(p, "r:gz") as tar:
                    target_member = None
                    for m in tar.getmembers():
                        if m.name == "theme.json" or m.name.endswith("/theme.json"):
                            target_member = m
                            break
                    if not target_member:
                        raise ThemeValidationError(f"Missing theme.json inside .godtheme archive '{p}'.")
                    f = tar.extractfile(target_member)
                    theme_data = json.loads(f.read().decode("utf-8"))
            elif p.is_file():
                theme_data = json.loads(p.read_text(encoding="utf-8"))
            elif (self.themes_dir / str(theme_input) / "theme.json").is_file():
                theme_data = json.loads((self.themes_dir / str(theme_input) / "theme.json").read_text(encoding="utf-8"))
            else:
                raise ThemeValidationError(f"Could not locate theme: '{theme_input}'")

        validate_theme_dict(theme_data)
        self.active_theme = theme_data
        self._save_state(self.active_theme)
        return self.active_theme

    def export_css(self):
        """Generate standardized desktop CSS stylesheet from current palette."""
        c = self.active_theme["colors"]
        css_lines = [
            "/* --- GOD Desktop Appearance Stylesheet (Auto-generated) --- */",
            ":root {",
            f"  --god-color-background: {c['background']};",
            f"  --god-color-surface: {c['surface']};",
            f"  --god-color-accent: {c['accent']};",
            f"  --god-color-highlight: {c['highlight']};",
            f"  --god-color-space-blue: {c['space_blue']};",
            f"  --god-color-text: {c['text']};",
            f"  --god-color-text-highlight: {c['text_highlight']};",
            "}",
            "",
            "/* Window Decoration (Windows 7 / XP inspired with modern acrylic blur) */",
            ".god-window {",
            "  background-color: var(--god-color-surface);",
            "  border: 1px solid var(--god-color-accent);",
            "  border-radius: 6px;",
            "  color: var(--god-color-text);",
            "}",
            ".god-window-titlebar {",
            "  background-color: var(--god-color-background);",
            "  color: var(--god-color-text-highlight);",
            "  border-bottom: 2px solid var(--god-color-highlight);",
            "}",
            "",
            "/* Taskbar / Dock */",
            ".god-taskbar {",
            "  background-color: var(--god-color-background);",
            "  border-top: 2px solid var(--god-color-highlight);",
            "}",
            ".god-start-button {",
            "  color: var(--god-color-highlight);",
            "  font-weight: bold;",
            "}",
            ".god-start-button:hover {",
            "  color: var(--god-color-accent);",
            "}",
            "",
            "/* Classic 2-Column Start Menu */",
            ".god-start-menu {",
            "  background-color: var(--god-color-surface);",
            "  border: 2px solid var(--god-color-highlight);",
            "}",
            ".god-start-menu-left {",
            "  background-color: var(--god-color-background);",
            "}",
        ]
        return "\n".join(css_lines) + "\n"

    def export_godtheme_package(self, theme_dir, output_path):
        """Package a theme directory into a .godtheme archive."""
        tdir = Path(theme_dir)
        tjson = tdir / "theme.json"
        if not tjson.is_file():
            raise ThemeValidationError(f"Missing theme.json in directory: '{theme_dir}'")

        validate_theme_dict(json.loads(tjson.read_text(encoding="utf-8")))

        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        with tarfile.open(out, "w:gz") as tar:
            tar.add(tdir, arcname=".")
        return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--themes-dir", type=Path, help="Themes storage directory")
    parser.add_argument("--state-file", type=Path, help="Active theme state file")
    subparsers = parser.add_subparsers(dest="command")

    # info
    subparsers.add_parser("info", help="Show active theme details")

    # colors
    subparsers.add_parser("colors", help="List active colors")

    # set-color
    p_set = subparsers.add_parser("set-color", help="Set palette color")
    p_set.add_argument("color_key", help="Color key (e.g. accent, highlight)")
    p_set.add_argument("hex_value", help="Hex color code (e.g. #FF7900)")

    # reset-colors
    subparsers.add_parser("reset-colors", help="Reset palette to original defaults")

    # export-css
    p_css = subparsers.add_parser("export-css", help="Export active stylesheet as CSS")
    p_css.add_argument("--output", type=Path, help="Output file path")

    args = parser.parse_args()

    engine = AppearanceEngine(themes_dir=args.themes_dir, state_file=args.state_file)

    if args.command == "info" or not args.command:
        print(json.dumps(engine.active_theme, indent=2))
        return 0
    elif args.command == "colors":
        print(json.dumps(engine.get_colors(), indent=2))
        return 0
    elif args.command == "set-color":
        res = engine.set_color(args.color_key, args.hex_value)
        print(f"Updated {args.color_key}: {res[args.color_key]}")
        return 0
    elif args.command == "reset-colors":
        res = engine.reset_colors()
        print("Reset to theme defaults:", json.dumps(res, indent=2))
        return 0
    elif args.command == "export-css":
        css = engine.export_css()
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(css, encoding="utf-8")
            print(f"CSS saved to: {args.output}")
        else:
            print(css)
        return 0

    return 0


if __name__ == "__main__":
    sys.exit(main())

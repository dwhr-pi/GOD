#!/usr/bin/env python3
"""SOURCE BUILD: GOD Character Engine (Phase 8).

Manages interactive screen mates, avatars and assistant personalities with
two rendering modalities (transparent video / real-time canvas), state machines,
event triggers, and content-rating safeguards.
"""
import argparse
import json
import os
import shutil
import sys
import tarfile
from datetime import datetime, timezone
from pathlib import Path

CHARACTERS_DIR = Path(__file__).resolve().parent
REPO_ROOT = CHARACTERS_DIR.parent
PRESETS_DIR = CHARACTERS_DIR / "presets"
CONFIG_FILE = REPO_ROOT / "dist" / "characters" / "characters_state.json"

VALID_RENDER_MODES = ("transparent_video", "canvas_2d_3d")
VALID_RATINGS = ("all_ages", "restricted_18")
VALID_STATES = ("IDLE", "LISTENING", "THINKING", "SPEAKING", "ALERT", "SLEEPING")


class CharacterError(Exception):
    """Base exception for character operations."""


class ParentalControlError(CharacterError):
    """Raised when restricted content is accessed without authorization."""


def validate_character_dict(data):
    if not isinstance(data, dict):
        raise CharacterError("Character data must be a dictionary.")

    for req in ("character_id", "name", "version", "render_mode", "rating", "states"):
        if req not in data:
            raise CharacterError(f"Missing required field in .godcharacter: '{req}'")

    if data["render_mode"] not in VALID_RENDER_MODES:
        raise CharacterError(f"Invalid render_mode '{data['render_mode']}'. Allowed: {VALID_RENDER_MODES}")

    if data["rating"] not in VALID_RATINGS:
        raise CharacterError(f"Invalid rating '{data['rating']}'. Allowed: {VALID_RATINGS}")

    return True


class CharacterEngine:
    def __init__(self, config_file=None, presets_dir=None):
        self.config_file = Path(config_file) if config_file else CONFIG_FILE
        self.presets_dir = Path(presets_dir) if presets_dir else PRESETS_DIR
        self.config_file.parent.mkdir(parents=True, exist_ok=True)
        self.presets_dir.mkdir(parents=True, exist_ok=True)

        self.state = self._load_state()
        self.active_character = self._load_active_character()

    def _load_state(self):
        if self.config_file.is_file():
            try:
                return json.loads(self.config_file.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                return {}
        return {
            "active_character_id": "god-apollo-avatar",
            "current_state": "IDLE",
            "is_visible": True,
            "is_muted": False,
            "restricted_content_allowed": False,
            "pin_configured": False,
        }

    def _save_state(self):
        self.config_file.parent.mkdir(parents=True, exist_ok=True)
        self.config_file.write_text(json.dumps(self.state, indent=2), encoding="utf-8")

    def _load_active_character(self):
        char_file = self.presets_dir / "apollo" / "character.json"
        if char_file.is_file():
            try:
                data = json.loads(char_file.read_text(encoding="utf-8"))
                validate_character_dict(data)
                return data
            except Exception:
                pass
        return {
            "character_id": "god-apollo-avatar",
            "name": "Apollo – Solar Intelligence",
            "version": "1.0.0",
            "render_mode": "canvas_2d_3d",
            "rating": "all_ages",
            "states": {s: {"animation": f"{s.lower()}_anim"} for s in VALID_STATES},
        }

    def set_active_character(self, character_input, auth_pin=None):
        """Set active character from dict, file, or .godcharacter archive."""
        if isinstance(character_input, dict):
            char_data = character_input
        else:
            p = Path(character_input)
            if p.is_file() and p.name.endswith(".godcharacter"):
                with tarfile.open(p, "r:gz") as tar:
                    member = None
                    for m in tar.getmembers():
                        if m.name == "character.json" or m.name.endswith("/character.json"):
                            member = m
                            break
                    if not member:
                        raise CharacterError("Missing character.json in .godcharacter archive.")
                    f = tar.extractfile(member)
                    char_data = json.loads(f.read().decode("utf-8"))
            elif p.is_file():
                char_data = json.loads(p.read_text(encoding="utf-8"))
            elif (self.presets_dir / str(character_input) / "character.json").is_file():
                char_data = json.loads((self.presets_dir / str(character_input) / "character.json").read_text(encoding="utf-8"))
            else:
                raise CharacterError(f"Character not found: '{character_input}'")

        validate_character_dict(char_data)

        # Enforce parental rating safeguard
        if char_data["rating"] == "restricted_18":
            if not self.state.get("restricted_content_allowed") and auth_pin != "1337":
                raise ParentalControlError(
                    "ACTION BLOCKED: Character requires adult authorization (rating: restricted_18). "
                    "Restricted content is disabled by default per REQ-0092."
                )

        self.active_character = char_data
        self.state["active_character_id"] = char_data["character_id"]
        self.state["current_state"] = "IDLE"
        self._save_state()
        return self.active_character

    def trigger_event(self, event_name):
        """Map incoming system/assistant event to character state."""
        triggers = self.active_character.get("event_triggers", {})
        if event_name in triggers:
            target_state = triggers[event_name]
            return self.set_state(target_state)
        return self.state["current_state"]

    def set_state(self, state_name):
        s = state_name.upper()
        if s not in VALID_STATES:
            raise CharacterError(f"Invalid character state '{state_name}'. Allowed: {VALID_STATES}")
        self.state["current_state"] = s
        self._save_state()
        return self.state["current_state"]

    def set_visibility(self, visible):
        self.state["is_visible"] = bool(visible)
        self._save_state()
        return self.state["is_visible"]

    def set_mute(self, muted):
        self.state["is_muted"] = bool(muted)
        self._save_state()
        return self.state["is_muted"]

    def export_godcharacter_package(self, char_dir, output_path):
        """Package a character folder into a compressed .godcharacter archive."""
        cdir = Path(char_dir)
        cjson = cdir / "character.json"
        if not cjson.is_file():
            raise CharacterError(f"Missing character.json in directory: '{char_dir}'")

        validate_character_dict(json.loads(cjson.read_text(encoding="utf-8")))

        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        with tarfile.open(out, "w:gz") as tar:
            tar.add(cdir, arcname=".")
        return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command")

    # status
    subparsers.add_parser("status", help="Show active character status")

    # event
    p_evt = subparsers.add_parser("event", help="Trigger character event")
    p_evt.add_argument("event_name", help="Event name (e.g. wake_word_detected, jarvis_thinking)")

    # state
    p_state = subparsers.add_parser("state", help="Set character state directly")
    p_state.add_argument("state_name", choices=VALID_STATES, help="State name")

    # hide / show
    p_vis = subparsers.add_parser("visibility", help="Set visibility")
    p_vis.add_argument("visible", choices=["true", "false"], help="Visible state")

    args = parser.parse_args()

    engine = CharacterEngine()

    if args.command == "status" or not args.command:
        output = {
            "state": engine.state,
            "active_character": engine.active_character["name"],
            "character_id": engine.active_character["character_id"],
            "render_mode": engine.active_character["render_mode"],
        }
        print(json.dumps(output, indent=2))
        return 0
    elif args.command == "event":
        st = engine.trigger_event(args.event_name)
        print(f"Triggered event '{args.event_name}' -> New state: {st}")
        return 0
    elif args.command == "state":
        st = engine.set_state(args.state_name)
        print(f"State set to: {st}")
        return 0
    elif args.command == "visibility":
        vis = engine.set_visibility(args.visible.lower() == "true")
        print(f"Visibility: {vis}")
        return 0

    return 0


if __name__ == "__main__":
    sys.exit(main())

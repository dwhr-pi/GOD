#!/usr/bin/env python3
"""SOURCE BUILD: GOD Retro & Emulator Manager (Phase 9).

Manages Commodore (VICE: C64, C128, VIC-20), DOS (DOSBox-X / Staging),
Amiga (FS-UAE) and Libretro/RetroArch multi-system emulation profiles.
Enforces the legal BIOS/ROM model (REQ-0131): no proprietary assets are distributed;
provides SHA-256 integrity verification for user-supplied BIOS images.
"""
import argparse
import hashlib
import json
import os
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

COMPAT_DIR = Path(__file__).resolve().parent
REPO_ROOT = COMPAT_DIR.parents[1]
DEFAULT_CONFIG_FILE = REPO_ROOT / "dist" / "compatibility" / "retro_config.json"
DEFAULT_STORAGE_ROOT = REPO_ROOT / "dist" / "retro"

# Supported Systems and Emulation Runners
SUPPORTED_SYSTEMS = {
    "c64": {
        "name": "Commodore 64",
        "category": "computer",
        "runner": "vice-x64sc",
        "extensions": [".d64", ".t64", ".prg", ".crt", ".tap", ".g64"],
        "default_shader": "black-gold-crt",
        "requires_bios": False,
        "bios_files": ["kernal", "basic", "chargen"],
    },
    "c128": {
        "name": "Commodore 128",
        "category": "computer",
        "runner": "vice-x128",
        "extensions": [".d64", ".d71", ".d81", ".prg", ".g64"],
        "default_shader": "black-gold-crt",
        "requires_bios": False,
        "bios_files": ["kernal128", "basic128"],
    },
    "vic20": {
        "name": "Commodore VIC-20",
        "category": "computer",
        "runner": "vice-xvic",
        "extensions": [".prg", ".crt", ".d64", ".tap"],
        "default_shader": "black-gold-crt",
        "requires_bios": False,
        "bios_files": ["kernal_vic20", "basic_vic20"],
    },
    "amiga": {
        "name": "Commodore Amiga (500/1200)",
        "category": "computer",
        "runner": "fs-uae",
        "extensions": [".adf", ".ipf", ".lha", ".hdf", ".dms"],
        "default_shader": "crt-scanlines",
        "requires_bios": True,
        "bios_files": ["kick34005.a500", "kick40068.a1200"],
    },
    "dos": {
        "name": "MS-DOS / PC-DOS",
        "category": "pc",
        "runner": "dosbox-staging",
        "extensions": [".com", ".exe", ".bat", ".conf"],
        "default_shader": "black-gold-crt",
        "requires_bios": False,
        "bios_files": [],
    },
    "arcade": {
        "name": "Arcade Classics",
        "category": "arcade",
        "runner": "retroarch",
        "core": "mame2003_plus_libretro.so",
        "extensions": [".zip", ".chd"],
        "default_shader": "crt-scanlines",
        "requires_bios": False,
        "bios_files": ["neogeo.zip"],
    },
    "nes": {
        "name": "Nintendo Entertainment System",
        "category": "console",
        "runner": "retroarch",
        "core": "fceumm_libretro.so",
        "extensions": [".nes", ".unf", ".fds"],
        "default_shader": "crt-scanlines",
        "requires_bios": False,
        "bios_files": [],
    },
    "snes": {
        "name": "Super Nintendo",
        "category": "console",
        "runner": "retroarch",
        "core": "snes9x_libretro.so",
        "extensions": [".sfc", ".smc"],
        "default_shader": "crt-scanlines",
        "requires_bios": False,
        "bios_files": [],
    },
    "genesis": {
        "name": "Sega Mega Drive / Genesis",
        "category": "console",
        "runner": "retroarch",
        "core": "genesis_plus_gx_libretro.so",
        "extensions": [".md", ".bin", ".gen"],
        "default_shader": "crt-scanlines",
        "requires_bios": False,
        "bios_files": [],
    },
    "gameboy": {
        "name": "Nintendo Game Boy / Color",
        "category": "handheld",
        "runner": "retroarch",
        "core": "gambatte_libretro.so",
        "extensions": [".gb", ".gbc"],
        "default_shader": "lcd-grid",
        "requires_bios": False,
        "bios_files": ["gb_bios.bin"],
    },
    "gba": {
        "name": "Nintendo Game Boy Advance",
        "category": "handheld",
        "runner": "retroarch",
        "core": "mgba_libretro.so",
        "extensions": [".gba"],
        "default_shader": "lcd-grid",
        "requires_bios": False,
        "bios_files": ["gba_bios.bin"],
    },
    "psx": {
        "name": "Sony PlayStation",
        "category": "console",
        "runner": "retroarch",
        "core": "beetle_psx_hw_libretro.so",
        "extensions": [".cue", ".iso", ".chd", ".bin", ".pbp"],
        "default_shader": "crt-scanlines",
        "requires_bios": True,
        "bios_files": ["scph5501.bin", "scph5502.bin", "scph5500.bin"],
    },
}

# Known Reference BIOS SHA-256 Checksums for Integrity Validation (REQ-0131 Legal Model)
KNOWN_BIOS_CHECKSUMS = {
    # Amiga Kickstart 1.3 (A500)
    "8524eb537d11ec2773b457a66f06bfe46864f162706b14b77ed0479ab15c799d": {
        "filename": "kick34005.a500",
        "description": "Amiga Kickstart 1.3 rev 34.005",
        "system": "amiga",
    },
    # Amiga Kickstart 3.1 (A1200)
    "646773759326fbac3b2311fd8c8793ee60134442d3e14737d2f95c023d6118d0": {
        "filename": "kick40068.a1200",
        "description": "Amiga Kickstart 3.1 rev 40.068",
        "system": "amiga",
    },
    # PlayStation BIOS (USA)
    "924e392ed05558ffdb115408c263dccf886e9020477831303ba7f7db1445152e": {
        "filename": "scph5501.bin",
        "description": "Sony PlayStation BIOS NTSC-U v3.0",
        "system": "psx",
    },
    # PlayStation BIOS (Europe)
    "32736f17079d0b2b70244011565d9894f571833f103254caab342e37337583da": {
        "filename": "scph5502.bin",
        "description": "Sony PlayStation BIOS PAL v3.0",
        "system": "psx",
    },
    # Game Boy Advance BIOS
    "a650eb26639c4a7996c5613c7ee80d38e21975b922a98e85579d464871d3a5c2": {
        "filename": "gba_bios.bin",
        "description": "Nintendo Game Boy Advance Boot ROM",
        "system": "gba",
    },
}

SHADER_PROFILES = {
    "black-gold-crt": {
        "name": "GOD Signature Black & Gold CRT",
        "description": "Deep black contrast (#050505) with gold/amber phosphor glow and subtle aperture grille scanlines.",
        "params": {
            "bloom": 0.35,
            "scanline_weight": 0.40,
            "mask_type": "trinitron",
            "tint_r": 1.05,
            "tint_g": 0.95,
            "tint_b": 0.65,
        },
    },
    "crt-scanlines": {
        "name": "Classic CRT Scanlines",
        "description": "Accurate 240p/480i CRT simulation with curved glass and RGB phosphor triads.",
        "params": {"bloom": 0.20, "scanline_weight": 0.50, "mask_type": "shadowmask"},
    },
    "sharp-bilinear": {
        "name": "Sharp Bilinear Integer Scale",
        "description": "Pixel-perfect integer scaling without pixel wobbling or blur.",
        "params": {"integer_scale": True, "filter": "nearest"},
    },
    "lcd-grid": {
        "name": "Handheld LCD Grid",
        "description": "Subtle dot-matrix grid with authentic LCD response for Game Boy/GBA.",
        "params": {"grid_strength": 0.30, "ghosting": 0.15},
    },
}


class RetroError(Exception):
    """Base exception for Retro & Emulator operations."""


class RetroManager:
    def __init__(self, config_file=None, storage_root=None):
        self.config_file = Path(config_file) if config_file else DEFAULT_CONFIG_FILE
        self.storage_root = Path(storage_root) if storage_root else DEFAULT_STORAGE_ROOT

        # Ensure subdirectories exist
        self.bios_dir = self.storage_root / "bios"
        self.roms_dir = self.storage_root / "roms"
        self.saves_dir = self.storage_root / "saves"
        self.states_dir = self.storage_root / "states"
        self.configs_dir = self.storage_root / "configs"

        for d in (self.bios_dir, self.roms_dir, self.saves_dir, self.states_dir, self.configs_dir):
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
        config = {
            "schema_version": 1,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "default_theme_shader": "black-gold-crt",
            "global_audio_latency_ms": 64,
            "rewind_enabled": True,
            "systems": {},
            "games": {},
        }
        for sys_id, sys_info in SUPPORTED_SYSTEMS.items():
            config["systems"][sys_id] = {
                "id": sys_id,
                "name": sys_info["name"],
                "enabled": True,
                "runner": sys_info["runner"],
                "core": sys_info.get("core"),
                "default_shader": sys_info["default_shader"],
                "custom_cycles": 3000 if sys_id == "dos" else None,
                "sound_card": "sb16" if sys_id == "dos" else "sid_8580",
            }
        return config

    def list_systems(self):
        """Returns all supported retro and emulator platforms."""
        result = []
        for sys_id, sys_info in SUPPORTED_SYSTEMS.items():
            bios_status = self.check_bios_status(sys_id)
            result.append(
                {
                    "id": sys_id,
                    "name": sys_info["name"],
                    "category": sys_info["category"],
                    "runner": sys_info["runner"],
                    "core": sys_info.get("core"),
                    "extensions": sys_info["extensions"],
                    "requires_bios": sys_info["requires_bios"],
                    "bios_ready": bios_status["ready"],
                    "missing_bios": bios_status["missing"],
                }
            )
        return result

    def verify_bios_file(self, file_path):
        """Calculates SHA-256 of a BIOS candidate and checks against legal known hashes."""
        p = Path(file_path)
        if not p.is_file():
            raise RetroError(f"BIOS-Datei existiert nicht: {file_path}")

        hasher = hashlib.sha256()
        with open(p, "rb") as f:
            while chunk := f.read(65536):
                hasher.update(chunk)
        digest = hasher.hexdigest().lower()

        match = KNOWN_BIOS_CHECKSUMS.get(digest)
        return {
            "file": str(p),
            "sha256": digest,
            "verified": match is not None,
            "match_details": match,
        }

    def import_bios(self, source_path):
        """Imports a verified user-supplied BIOS file into dist/retro/bios/."""
        source = Path(source_path)
        if not source.is_file():
            raise RetroError(f"Quell-BIOS nicht gefunden: {source_path}")

        verification = self.verify_bios_file(source)
        target_name = (
            verification["match_details"]["filename"]
            if verification["match_details"]
            else source.name
        )
        dest = self.bios_dir / target_name
        shutil.copy2(source, dest)

        return {
            "imported_as": str(dest),
            "sha256": verification["sha256"],
            "verified": verification["verified"],
            "description": (
                verification["match_details"]["description"]
                if verification["match_details"]
                else "Unbekanntes BIOS / User-ROM"
            ),
        }

    def check_bios_status(self, system_id):
        """Checks whether all required and optional BIOS files for a system are present."""
        if system_id not in SUPPORTED_SYSTEMS:
            raise RetroError(f"Unbekanntes System: {system_id}")

        sys_info = SUPPORTED_SYSTEMS[system_id]
        required_list = sys_info.get("bios_files", [])
        requires_bios = sys_info.get("requires_bios", False)

        present = []
        missing = []

        for b in required_list:
            target = self.bios_dir / b
            if target.is_file():
                present.append(b)
            else:
                missing.append(b)

        ready = True
        if requires_bios and missing:
            # If at least one valid BIOS/Kickstart is present for Amiga or PSX, consider ready
            if system_id in ("amiga", "psx") and len(present) > 0:
                ready = True
            else:
                ready = False

        return {
            "system": system_id,
            "requires_bios": requires_bios,
            "ready": ready,
            "present": present,
            "missing": missing,
        }

    def scan_rom_directory(self, system_id, directory=None):
        """Scans a directory for matching ROMs and returns discovered candidates."""
        if system_id not in SUPPORTED_SYSTEMS:
            raise RetroError(f"Unbekanntes System: {system_id}")

        scan_path = Path(directory) if directory else (self.roms_dir / system_id)
        if not scan_path.is_dir():
            return []

        extensions = set(SUPPORTED_SYSTEMS[system_id]["extensions"])
        discovered = []

        for item in scan_path.rglob("*"):
            if item.is_file() and item.suffix.lower() in extensions:
                discovered.append(
                    {
                        "system": system_id,
                        "filename": item.name,
                        "path": str(item),
                        "size_bytes": item.stat().st_size,
                        "extension": item.suffix.lower(),
                    }
                )
        return discovered

    def register_game(self, game_id, title, system_id, rom_path, shader_profile=None, custom_args=""):
        """Registers a retro game into the GOD retro library."""
        if system_id not in SUPPORTED_SYSTEMS:
            raise RetroError(f"Ungueltiges System: {system_id}")

        rom_p = Path(rom_path)
        if not rom_p.is_file():
            raise RetroError(f"ROM-Datei existiert nicht: {rom_path}")

        valid_exts = SUPPORTED_SYSTEMS[system_id]["extensions"]
        if rom_p.suffix.lower() not in valid_exts:
            raise RetroError(
                f"Dateiendung {rom_p.suffix} wird fuer {system_id} nicht unterstuetzt (Gueltig: {valid_exts})"
            )

        selected_shader = shader_profile or SUPPORTED_SYSTEMS[system_id]["default_shader"]
        if selected_shader not in SHADER_PROFILES:
            raise RetroError(f"Unbekanntes Shader-Profil: {selected_shader}")

        game_entry = {
            "id": game_id,
            "title": title,
            "system": system_id,
            "rom_path": str(rom_p.resolve()),
            "shader_profile": selected_shader,
            "custom_args": custom_args,
            "registered_at": datetime.now(timezone.utc).isoformat(),
            "play_count": 0,
        }

        self.config["games"][game_id] = game_entry
        self._save_config()
        return game_entry

    def list_games(self, system_id=None):
        """Returns all registered games, optionally filtered by system."""
        games = list(self.config.get("games", {}).values())
        if system_id:
            return [g for g in games if g["system"] == system_id]
        return games

    def generate_launch_command(self, game_id, fullscreen=True):
        """Generates the launch command and environment for a registered retro game."""
        games = self.config.get("games", {})
        if game_id not in games:
            raise RetroError(f"Spiel nicht registriert: {game_id}")

        game = games[game_id]
        sys_id = game["system"]
        sys_info = SUPPORTED_SYSTEMS[sys_id]

        # Enforce legal BIOS check
        bios_status = self.check_bios_status(sys_id)
        if sys_info["requires_bios"] and not bios_status["ready"]:
            raise RetroError(
                f"Start von '{game['title']}' verweigert: Erforderliche BIOS-Dateien fehlen fuer {sys_id} ({bios_status['missing']}). "
                "Gemaess REQ-0131 duerfen keine proprietaeren BIOS-Dateien mitgeliefert werden. "
                "Bitte fuege deine rechtmaessig erworbene BIOS-Datei ueber import_bios() hinzu."
            )

        runner = sys_info["runner"]
        rom_path = game["rom_path"]
        shader = game["shader_profile"]
        custom_args = game["custom_args"]

        args = []
        env = {
            "GOD_RETRO_SYSTEM": sys_id,
            "GOD_RETRO_GAME": game_id,
            "GOD_SHADER_PROFILE": shader,
        }

        # Emulation runner specific command synthesis
        if runner == "vice-x64sc":
            args = ["x64sc", "-autostart", rom_path]
            if fullscreen:
                args.append("-fullscreen")
            args.extend(["-sounddev", "alsa", "-sidenginemodel", "8580"])

        elif runner == "vice-x128":
            args = ["x128", "-autostart", rom_path]
            if fullscreen:
                args.append("-fullscreen")

        elif runner == "vice-xvic":
            args = ["xvic", "-autostart", rom_path]
            if fullscreen:
                args.append("-fullscreen")

        elif runner == "dosbox-staging":
            conf_path = self.configs_dir / f"{game_id}_dosbox.conf"
            # Generate DOSBox autoexec configuration
            rom_dir = str(Path(rom_path).parent)
            rom_file = Path(rom_path).name
            conf_content = (
                f"[sdl]\nfullscreen={str(fullscreen).lower()}\n\n"
                f"[render]\naspect=true\nscaler=normal2x\n\n"
                f"[autoexec]\n"
                f"mount c \"{rom_dir}\"\n"
                f"c:\n"
                f"{rom_file}\n"
            )
            conf_path.write_text(conf_content, encoding="utf-8")
            args = ["dosbox-staging", "-conf", str(conf_path)]

        elif runner == "fs-uae":
            kick_path = self.bios_dir / "kick34005.a500"
            args = [
                "fs-uae",
                f"--floppy-drive-0={rom_path}",
                f"--kickstart-file={str(kick_path)}",
                f"--fullscreen={1 if fullscreen else 0}",
                "--video-sync=1",
            ]

        elif runner == "retroarch":
            core = sys_info.get("core")
            args = ["retroarch", "-L", core]
            if fullscreen:
                args.append("-f")
            args.extend(["--config", str(self.configs_dir / "retroarch.cfg")])
            args.append(rom_path)

        if custom_args:
            args.extend(custom_args.split())

        command_string = " ".join(f'"{a}"' if " " in a else a for a in args)

        return {
            "game_id": game_id,
            "system": sys_id,
            "runner": runner,
            "args": args,
            "command_string": command_string,
            "environment_variables": env,
            "working_directory": str(self.storage_root),
        }

    def remove_game(self, game_id):
        """Removes a registered game from the retro catalog."""
        if game_id not in self.config.get("games", {}):
            raise RetroError(f"Spiel nicht gefunden: {game_id}")
        del self.config["games"][game_id]
        self._save_config()
        return True


def main():
    parser = argparse.ArgumentParser(
        description="GOD Retro & Emulator Engine CLI (Commodore, DOS, Amiga, Libretro)"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # list-systems
    subparsers.add_parser("list-systems", help="List all supported retro gaming platforms")

    # list-games
    list_games_p = subparsers.add_parser("list-games", help="List registered games")
    list_games_p.add_argument("--system", help="Filter by system ID (e.g. c64, dos, amiga)")

    # check-bios
    check_bios_p = subparsers.add_parser("check-bios", help="Check BIOS requirements for a system")
    check_bios_p.add_argument("system", help="System ID (e.g. amiga, psx, c64)")

    # verify-bios
    verify_bios_p = subparsers.add_parser("verify-bios", help="Verify SHA-256 of candidate BIOS file")
    verify_bios_p.add_argument("file", help="Path to BIOS file")

    # import-bios
    import_bios_p = subparsers.add_parser("import-bios", help="Import verified BIOS file")
    import_bios_p.add_argument("file", help="Path to BIOS file")

    # register-game
    reg_p = subparsers.add_parser("register-game", help="Register a ROM file into the library")
    reg_p.add_argument("id", help="Unique game ID")
    reg_p.add_argument("title", help="Game Title")
    reg_p.add_argument("system", help="System ID (e.g. c64, dos, amiga, snes)")
    reg_p.add_argument("rom", help="Path to ROM file")
    reg_p.add_argument("--shader", default="black-gold-crt", help="Shader preset (default: black-gold-crt)")
    reg_p.add_argument("--args", default="", help="Additional command-line arguments")

    # launch-cmd
    launch_p = subparsers.add_parser("launch-cmd", help="Generate launch command for a registered game")
    launch_p.add_argument("id", help="Game ID")
    launch_p.add_argument("--windowed", action="store_true", help="Launch in windowed mode")

    args = parser.parse_args()
    mgr = RetroManager()

    if args.command == "list-systems":
        systems = mgr.list_systems()
        print(json.dumps(systems, indent=2))

    elif args.command == "list-games":
        games = mgr.list_games(args.system)
        print(json.dumps(games, indent=2))

    elif args.command == "check-bios":
        status = mgr.check_bios_status(args.system)
        print(json.dumps(status, indent=2))

    elif args.command == "verify-bios":
        res = mgr.verify_bios_file(args.file)
        print(json.dumps(res, indent=2))

    elif args.command == "import-bios":
        res = mgr.import_bios(args.file)
        print(json.dumps(res, indent=2))

    elif args.command == "register-game":
        res = mgr.register_game(args.id, args.title, args.system, args.rom, args.shader, args.args)
        print(json.dumps(res, indent=2))

    elif args.command == "launch-cmd":
        res = mgr.generate_launch_command(args.id, fullscreen=not args.windowed)
        print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()

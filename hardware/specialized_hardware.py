#!/usr/bin/env python3
"""SOURCE BUILD: GOD Specialized Hardware Manager (Phase 10, REQ-0140).

Provides hardware support and configuration for:
1. LG D2342PY 3D Monitor (Polarized stereoscopic row-interleaved 3D, SBS, Top-and-Bottom, EDID detection).
2. LG BH10LS30 Optical Drive (Blu-ray BD-R/RE, DVD±RW, CD, M-DISC archival storage).
3. LightScribe Direct Disc Labeling Engine with GOD Black & Gold styling.
"""
import argparse
import json
import os
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

COMPAT_DIR = Path(__file__).resolve().parent
REPO_ROOT = COMPAT_DIR.parent
DEFAULT_CONFIG_FILE = REPO_ROOT / "dist" / "hardware" / "specialized_hardware.json"

SUPPORTED_3D_MODES = ("2d_disabled", "row_interleaved", "side_by_side", "top_and_bottom")
SUPPORTED_OPTICAL_MEDIA = ("cd", "dvd", "bd_r", "bd_re", "m_disc", "unknown")


class HardwareSpecializationError(Exception):
    """Base exception for specialized hardware operations."""


class SpecializedHardwareManager:
    def __init__(self, config_file=None):
        self.config_file = Path(config_file) if config_file else DEFAULT_CONFIG_FILE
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
        return {
            "schema_version": 1,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "displays_3d": {
                "lg_d2342py": {
                    "model": "LG D2342PY",
                    "technology": "FPR Polarized 3D (Row-Interleaved)",
                    "resolution": "1920x1080@60Hz",
                    "glasses_type": "Passive Circular Polarized",
                    "active_mode": "2d_disabled",
                    "parallax_depth": 50,
                    "row_interleaved_inversion": False,
                    "edid_identifiers": ["GSM582A", "LG D2342P", "D2342PY"],
                }
            },
            "optical_drives": {
                "lg_bh10ls30": {
                    "model": "LG BH10LS30",
                    "interface": "SATA / ATAPI",
                    "device_node": "/dev/sr0",
                    "capabilities": {
                        "bd_read": True,
                        "bd_write": True,
                        "bd_speed_max": "10x",
                        "dvd_read": True,
                        "dvd_write": True,
                        "cd_read": True,
                        "cd_write": True,
                        "m_disc_support": True,
                        "lightscribe_supported": True,
                    },
                    "tray_status": "closed",
                    "media_loaded": False,
                    "media_type": "unknown",
                }
            },
            "lightscribe": {
                "contrast_level": "best",
                "default_template": "god_black_and_gold_disc",
            },
        }

    # === 3D Display Management (LG D2342PY) ===

    def get_3d_display_status(self, display_id="lg_d2342py"):
        """Returns the status and active 3D mode for a 3D display."""
        displays = self.config.get("displays_3d", {})
        if display_id not in displays:
            raise HardwareSpecializationError(f"3D-Display nicht registriert: {display_id}")
        return displays[display_id]

    def set_3d_mode(self, display_id, mode, parallax_depth=50, invert_rows=False):
        """Switches the stereoscopic display mode (2D, row_interleaved, SBS, top_and_bottom)."""
        displays = self.config.get("displays_3d", {})
        if display_id not in displays:
            raise HardwareSpecializationError(f"3D-Display nicht registriert: {display_id}")

        if mode not in SUPPORTED_3D_MODES:
            raise HardwareSpecializationError(
                f"Ungueltiger 3D-Modus: {mode} (Zulaessig: {SUPPORTED_3D_MODES})"
            )

        if not (0 <= parallax_depth <= 100):
            raise HardwareSpecializationError("Parallaxentiefe muss zwischen 0 und 100 liegen.")

        displays[display_id]["active_mode"] = mode
        displays[display_id]["parallax_depth"] = parallax_depth
        displays[display_id]["row_interleaved_inversion"] = invert_rows
        self._save_config()

        return displays[display_id]

    def generate_3d_compositor_shader(self, display_id="lg_d2342py"):
        """Generates the GLSL shader code for Wayland/X11 compositors for polarized row interleaving."""
        disp = self.get_3d_display_status(display_id)
        mode = disp["active_mode"]
        invert = "1" if disp.get("row_interleaved_inversion") else "0"

        shader_code = (
            "// GOD 3D Compositor Interlacer Shader for LG D2342PY FPR Polarized Display\n"
            "#version 330 core\n"
            "uniform sampler2D leftEyeTexture;\n"
            "uniform sampler2D rightEyeTexture;\n"
            "in vec2 texCoord;\n"
            "out vec4 fragColor;\n\n"
            "void main() {\n"
            f"    // 3D Mode: {mode}\n"
        )

        if mode == "2d_disabled":
            shader_code += "    fragColor = texture(leftEyeTexture, texCoord);\n"
        elif mode == "row_interleaved":
            shader_code += (
                "    int row = int(gl_FragCoord.y);\n"
                f"    bool is_even = ((row % 2) == {invert});\n"
                "    if (is_even) {\n"
                "        fragColor = texture(leftEyeTexture, texCoord);\n"
                "    } else {\n"
                "        fragColor = texture(rightEyeTexture, texCoord);\n"
                "    }\n"
            )
        elif mode == "side_by_side":
            shader_code += (
                "    vec2 uv_left = vec2(texCoord.x * 2.0, texCoord.y);\n"
                "    vec2 uv_right = vec2((texCoord.x - 0.5) * 2.0, texCoord.y);\n"
                "    if (texCoord.x < 0.5) {\n"
                "        fragColor = texture(leftEyeTexture, uv_left);\n"
                "    } else {\n"
                "        fragColor = texture(rightEyeTexture, uv_right);\n"
                "    }\n"
            )
        elif mode == "top_and_bottom":
            shader_code += (
                "    vec2 uv_top = vec2(texCoord.x, texCoord.y * 2.0);\n"
                "    vec2 uv_bottom = vec2(texCoord.x, (texCoord.y - 0.5) * 2.0);\n"
                "    if (texCoord.y < 0.5) {\n"
                "        fragColor = texture(leftEyeTexture, uv_top);\n"
                "    } else {\n"
                "        fragColor = texture(rightEyeTexture, uv_bottom);\n"
                "    }\n"
            )
        shader_code += "}\n"

        return {
            "display_id": display_id,
            "mode": mode,
            "shader_glsl": shader_code,
        }

    # === Optical Drive Management (LG BH10LS30) ===

    def get_optical_drive_status(self, drive_id="lg_bh10ls30"):
        """Returns details, capabilities and media status of the optical drive."""
        drives = self.config.get("optical_drives", {})
        if drive_id not in drives:
            raise HardwareSpecializationError(f"Optisches Laufwerk nicht registriert: {drive_id}")
        return drives[drive_id]

    def update_optical_media(self, drive_id, media_loaded, media_type="unknown", tray_status="closed"):
        """Updates simulated or detected disc media status."""
        drives = self.config.get("optical_drives", {})
        if drive_id not in drives:
            raise HardwareSpecializationError(f"Optisches Laufwerk nicht registriert: {drive_id}")

        if media_type not in SUPPORTED_OPTICAL_MEDIA:
            raise HardwareSpecializationError(f"Ungueltiger Medientyp: {media_type}")

        drives[drive_id]["media_loaded"] = bool(media_loaded)
        drives[drive_id]["media_type"] = media_type if media_loaded else "unknown"
        drives[drive_id]["tray_status"] = tray_status
        self._save_config()

        return drives[drive_id]

    def generate_tray_command(self, drive_id="lg_bh10ls30", action="eject"):
        """Generates eject or close command for optical drive."""
        drive = self.get_optical_drive_status(drive_id)
        dev = drive.get("device_node", "/dev/sr0")

        if action == "eject":
            args = ["eject", dev]
        elif action == "close":
            args = ["eject", "-t", dev]
        else:
            raise HardwareSpecializationError(f"Unbekannte Tray-Aktion: {action} (eject/close)")

        return {
            "drive_id": drive_id,
            "action": action,
            "device": dev,
            "args": args,
            "command_string": " ".join(args),
        }

    # === LightScribe Engine ===

    def generate_lightscribe_label(self, drive_id, title, subtitle=None, date_str=None, template="god_black_and_gold"):
        """Generates a Direct Disc Labeling instruction package for LightScribe discs."""
        drive = self.get_optical_drive_status(drive_id)
        if not drive.get("capabilities", {}).get("lightscribe_supported", False):
            raise HardwareSpecializationError(f"Laufwerk {drive_id} unterstuetzt kein LightScribe.")

        date_val = date_str or datetime.now(timezone.utc).strftime("%Y-%m-%d")
        sub = subtitle or "GOD Alpha – Apollo"

        # SVG layout in circular disc format (outer 120mm, inner hole 15mm) with Black & Gold styling
        svg_content = (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000" width="1000" height="1000">\n'
            f'  <defs>\n'
            f'    <radialGradient id="discShine" cx="50%" cy="50%" r="50%">\n'
            f'      <stop offset="0%" stop-color="#171717"/>\n'
            f'      <stop offset="85%" stop-color="#050505"/>\n'
            f'      <stop offset="100%" stop-color="#000000"/>\n'
            f'    </radialGradient>\n'
            f'  </defs>\n'
            f'  <!-- Disc Surface -->\n'
            f'  <circle cx="500" cy="500" r="490" fill="url(#discShine)" stroke="#D4AF37" stroke-width="4"/>\n'
            f'  <!-- Center Spindle Hole -->\n'
            f'  <circle cx="500" cy="500" r="100" fill="#000000" stroke="#FF7900" stroke-width="2"/>\n'
            f'  <!-- Circular Gold Accent Lines -->\n'
            f'  <circle cx="500" cy="500" r="450" fill="none" stroke="#D4AF37" stroke-dasharray="8,8" stroke-width="2" opacity="0.6"/>\n'
            f'  <circle cx="500" cy="500" r="160" fill="none" stroke="#D4AF37" stroke-width="1.5" opacity="0.8"/>\n'
            f'  <!-- Disc Typography (Gold & White) -->\n'
            f'  <text x="500" y="320" font-family="Segoe UI, Ubuntu, sans-serif" font-size="38" font-weight="bold" fill="#D4AF37" text-anchor="middle">{title}</text>\n'
            f'  <text x="500" y="375" font-family="Segoe UI, Ubuntu, sans-serif" font-size="22" fill="#E5E5E5" text-anchor="middle">{sub}</text>\n'
            f'  <text x="500" y="680" font-family="Segoe UI, Ubuntu, sans-serif" font-size="18" fill="#FF7900" text-anchor="middle">ARCHIVAL M-DISC / LIGHTSCRIBE</text>\n'
            f'  <text x="500" y="715" font-family="Segoe UI, Ubuntu, sans-serif" font-size="16" fill="#888888" text-anchor="middle">CREATION DATE: {date_val}</text>\n'
            f'</svg>\n'
        )

        return {
            "drive_id": drive_id,
            "template": template,
            "title": title,
            "subtitle": sub,
            "date": date_val,
            "contrast": self.config.get("lightscribe", {}).get("contrast_level", "best"),
            "svg_layout": svg_content,
            "estimated_burn_time_min": 18,
        }


def main():
    parser = argparse.ArgumentParser(
        description="GOD Specialized Hardware Manager (LG D2342PY 3D, LG BH10LS30 Optical/LightScribe)"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # status-3d
    subparsers.add_parser("status-3d", help="Get 3D display status")

    # set-3d-mode
    set_3d_p = subparsers.add_parser("set-3d-mode", help="Set 3D stereoscopic mode")
    set_3d_p.add_argument("mode", choices=list(SUPPORTED_3D_MODES))
    set_3d_p.add_argument("--depth", type=int, default=50, help="Parallax depth (0-100)")
    set_3d_p.add_argument("--invert", action="store_true", help="Invert interleaved row order")

    # shader-3d
    subparsers.add_parser("shader-3d", help="Generate compositor GLSL shader for 3D")

    # status-optical
    subparsers.add_parser("status-optical", help="Get optical drive status")

    # tray-optical
    tray_p = subparsers.add_parser("tray-optical", help="Eject or close optical drive tray")
    tray_p.add_argument("action", choices=["eject", "close"])

    # lightscribe-label
    ls_p = subparsers.add_parser("lightscribe-label", help="Generate LightScribe disc label layout")
    ls_p.add_argument("title", help="Disc title")
    ls_p.add_argument("--sub", default="", help="Disc subtitle")

    args = parser.parse_args()
    mgr = SpecializedHardwareManager()

    if args.command == "status-3d":
        print(json.dumps(mgr.get_3d_display_status(), indent=2))

    elif args.command == "set-3d-mode":
        res = mgr.set_3d_mode("lg_d2342py", args.mode, args.depth, args.invert)
        print(json.dumps(res, indent=2))

    elif args.command == "shader-3d":
        print(json.dumps(mgr.generate_3d_compositor_shader("lg_d2342py"), indent=2))

    elif args.command == "status-optical":
        print(json.dumps(mgr.get_optical_drive_status(), indent=2))

    elif args.command == "tray-optical":
        print(json.dumps(mgr.generate_tray_command("lg_bh10ls30", args.action), indent=2))

    elif args.command == "lightscribe-label":
        print(json.dumps(mgr.generate_lightscribe_label("lg_bh10ls30", args.title, args.sub), indent=2))


if __name__ == "__main__":
    main()

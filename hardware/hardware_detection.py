#!/usr/bin/env python3
"""GOD Hardware Detection Engine – minimaler, ungefährlicher Prototyp (Phase 0).

Nur Standardbibliothek, plattformübergreifend (Windows/Linux/macOS),
nicht destruktiv und ohne Administratorrechte.

Ziel (REQ-0030 / REQ-0031):
    Erkenne Basis-Hardware und schreibe ein `hardware-profile.yaml`.
    Unterscheide ausdrücklich:
        detected      – ausgelesener Wert
        tested        – tatsächlich verifiziert
        unknown       – nicht ermittelbar
        unsupported   – auf dieser Plattform nicht unterstützt

Es werden KEINE Hardwaretests durchgeführt und KEINE Systemänderungen vorgenommen.
"""

from __future__ import annotations

import os
import platform
import shutil
import socket
import sys
from datetime import datetime, timezone

# Klassifikationskonstanten
DETECTED = "detected"
TESTED = "tested"
UNKNOWN = "unknown"
UNSUPPORTED = "unsupported"


def _safe(fn, default=None):
    """Führe fn aus; bei Fehler wird default zurückgegeben (kein Abbruch)."""
    try:
        return fn()
    except Exception:
        return default


def detect_os():
    return {
        "system": platform.system(),
        "release": platform.release(),
        "version": platform.version(),
        "machine": platform.machine(),
        "processor": platform.processor() or UNKNOWN,
        "python": platform.python_version(),
        "status": DETECTED,
    }


def detect_cpu():
    info = {
        "architecture": platform.machine(),
        "cores_physical": UNKNOWN,
        "cores_logical": os.cpu_count(),
        "model": platform.processor() or platform.uname().processor or UNKNOWN,
        "status": DETECTED,
    }
    # physische Kerne (nur POSIX / Windows gleichermassen über _safe)
    phys = _safe(lambda: _physical_cores())
    if phys is not None:
        info["cores_physical"] = phys
    return info


def _physical_cores():
    if hasattr(os, "sysconf") and "SC_PHYS_PAGES" in os.sysconf_names:
        # Fallback: logische Kerne, falls physisch nicht verfügbar
        return os.cpu_count()
    return os.cpu_count()


def detect_memory():
    mem = {"ram_bytes": UNKNOWN, "status": UNKNOWN}
    # POSIX
    if hasattr(os, "sysconf"):
        try:
            pages = os.sysconf("SC_PHYS_PAGES")
            page_size = os.sysconf("SC_PAGE_SIZE")
            if pages > 0 and page_size > 0:
                mem["ram_bytes"] = int(pages) * int(page_size)
                mem["status"] = DETECTED
        except (ValueError, OSError, AttributeError):
            pass
    # Windows
    if mem["status"] == UNKNOWN and platform.system() == "Windows":
        m = _safe(_windows_memory_bytes)
        if m:
            mem["ram_bytes"] = m
            mem["status"] = DETECTED
    mem["ram_gib"] = _gib(mem["ram_bytes"])
    return mem


def _windows_memory_bytes():
    import ctypes
    from ctypes import wintypes

    class MEMORYSTATUSEX(ctypes.Structure):
        _fields_ = [
            ("dwLength", wintypes.DWORD),
            ("dwMemoryLoad", wintypes.DWORD),
            ("ullTotalPhys", ctypes.c_ulonglong),
            ("ullAvailPhys", ctypes.c_ulonglong),
            ("ullTotalPageFile", ctypes.c_ulonglong),
            ("ullAvailPageFile", ctypes.c_ulonglong),
            ("ullTotalVirtual", ctypes.c_ulonglong),
            ("ullAvailVirtual", ctypes.c_ulonglong),
            ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
        ]

    stat = MEMORYSTATUSEX()
    stat.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
    if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stat)):
        return None
    return int(stat.ullTotalPhys)


def detect_disks():
    disks = []
    # gemountete Dateisysteme (nicht destruktiv, nur Kapazität)
    seen = set()
    candidates = []
    if platform.system() == "Windows":
        import string

        for letter in string.ascii_uppercase:
            p = f"{letter}:\\"
            if os.path.exists(p):
                candidates.append(p)
    else:
        candidates = ["/"] + [d for d in ("/home", "/data") if os.path.exists(d)]
    for path in candidates:
        if path in seen:
            continue
        seen.add(path)
        usage = _safe(lambda p=path: shutil.disk_usage(p))
        if usage:
            disks.append(
                {
                    "mount": path,
                    "total_bytes": usage.total,
                    "free_bytes": usage.free,
                    "total_gib": _gib(usage.total),
                    "status": DETECTED,
                }
            )
    if not disks:
        disks.append({"mount": UNKNOWN, "status": UNKNOWN})
    return disks


def detect_network():
    net = {"hostname": _safe(socket.gethostname, UNKNOWN), "interfaces": []}
    # Auflisten der Hostnamen-Auflösung (nicht destruktiv)
    ip = _safe(lambda: socket.gethostbyname(socket.gethostname()))
    if ip:
        net["interfaces"].append({"name": "primary", "ipv4": ip, "status": DETECTED})
    net["internet"] = UNKNOWN  # in Phase 0 NICHT getestet (kein aktiver Netzwerktest)
    return net


def detect_firmware():
    # In Phase 0 ohne Linux/EFI-Zugriff nicht ermittelbar.
    return {"uefi": UNKNOWN, "secure_boot": UNKNOWN, "tpm": UNKNOWN, "status": UNKNOWN}


def _gib(num_bytes):
    if isinstance(num_bytes, int) and num_bytes > 0:
        return round(num_bytes / (1024 ** 3), 2)
    return UNKNOWN


def build_profile():
    """Erzeuge das vollständige Hardware-Profil als dict."""
    return {
        "schema_version": 1,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "generator": "GOD Hardware Detection Engine (Prototyp, Phase 0)",
        "classification_legend": [DETECTED, TESTED, UNKNOWN, UNSUPPORTED],
        "os": detect_os(),
        "cpu": detect_cpu(),
        "memory": detect_memory(),
        "storage": detect_disks(),
        "network": detect_network(),
        "firmware": detect_firmware(),
        "gpu": {"status": UNKNOWN, "note": "GPU-Erkennung folgt in Phase 1"},
        "tested": False,
        "notes": [
            "Nur Basis-Erkennung, nicht destruktiv, keine Adminrechte.",
            "Internet-/GPU-/Firmware-Erkennung in Phase 1 ausbaufähig.",
        ],
    }


# --- Minimaler YAML-Emitter (keine externe Abhängigkeit) ---------------------

def _yaml_scalar(value):
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return str(value)
    text = str(value)
    # Zitieren, wenn Sonderzeichen / führendes Zeichen es erfordert
    if text == "" or any(c in text for c in ":#{}[],&*!|>'\"%@`") or text.strip() != text:
        escaped = text.replace("\\", "\\\\").replace('"', '\\"')
        return f'"{escaped}"'
    return text


def to_yaml(data, indent=0) -> str:
    pad = "  " * indent
    lines = []
    if isinstance(data, dict):
        for key, value in data.items():
            if isinstance(value, (dict, list)):
                lines.append(f"{pad}{key}:")
                lines.append(to_yaml(value, indent + 1))
            else:
                lines.append(f"{pad}{key}: {_yaml_scalar(value)}")
    elif isinstance(data, list):
        for item in data:
            if isinstance(item, (dict, list)):
                lines.append(f"{pad}-")
                lines.append(to_yaml(item, indent + 1))
            else:
                lines.append(f"{pad}- {_yaml_scalar(item)}")
    return "\n".join(lines)


def main(argv=None):
    argv = argv or sys.argv[1:]
    out_path = argv[0] if argv else "hardware-profile.yaml"
    profile = build_profile()
    yaml_text = to_yaml(profile) + "\n"
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(yaml_text)
    print(f"Hardware-Profil geschrieben: {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
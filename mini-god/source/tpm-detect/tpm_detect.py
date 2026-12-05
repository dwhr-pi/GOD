#!/usr/bin/env python3
"""SOURCE BUILD: Report Trusted Platform Module (TPM 2.0 / 1.2) presence, device nodes and version as JSON."""
import argparse
import json
import os
import platform
import sys
from pathlib import Path


def probe_windows_tpm():
    """Probe TPM status on Windows via TBS (TPM Base Services) or Registry."""
    info = {"tpm_present": False, "tpm_version": "none", "manufacturer": "unknown", "device_nodes": []}
    try:
        import ctypes
        from ctypes import wintypes

        # Structure for TPM_DEVICE_INFO
        # struct TPM_DEVICE_INFO { UINT32 structVersion; UINT32 tpmVersion; UINT32 tpmInterfaceType; UINT32 tpmImpRevision; }
        class TPM_DEVICE_INFO(ctypes.Structure):
            _fields_ = [
                ("structVersion", wintypes.DWORD),
                ("tpmVersion", wintypes.DWORD),
                ("tpmInterfaceType", wintypes.DWORD),
                ("tpmImpRevision", wintypes.DWORD),
            ]

        tbs = ctypes.windll.tbs
        dev_info = TPM_DEVICE_INFO()
        dev_info.structVersion = 1
        res = tbs.Tbsi_GetDeviceInfo(ctypes.sizeof(dev_info), ctypes.byref(dev_info))
        if res == 0:  # TBS_SUCCESS
            info["tpm_present"] = True
            info["device_nodes"] = ["TBS"]
            if dev_info.tpmVersion == 2:  # TPM_VERSION_20
                info["tpm_version"] = "2.0"
            elif dev_info.tpmVersion == 1:  # TPM_VERSION_12
                info["tpm_version"] = "1.2"
            else:
                info["tpm_version"] = "unknown"
            return info
    except Exception:
        pass

    # Fallback to Registry check on Windows
    try:
        import winreg
        key_path = r"SYSTEM\CurrentControlSet\Services\TPM\WMI"
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, key_path) as k:
            info["tpm_present"] = True
            info["device_nodes"] = ["TBS/WMI"]
            try:
                ver_val, _ = winreg.QueryValueEx(k, "SpecVersion")
                info["tpm_version"] = str(ver_val).split(",")[0].strip()
            except OSError:
                info["tpm_version"] = "2.0"
    except OSError:
        pass

    return info


def scan_tpm(sysfs_tpm_path=None, dev_dir_path=None):
    errors = []
    data = {
        "status": "unknown",
        "tpm_present": False,
        "tpm_version": "none",
        "device_nodes": [],
        "manufacturer": "unknown",
        "errors": errors,
    }

    used_linux_paths = False

    # Check sysfs TPM entries
    if sysfs_tpm_path is not None and sysfs_tpm_path.is_dir():
        used_linux_paths = True
        try:
            tpm_entries = sorted([d for d in sysfs_tpm_path.iterdir() if d.is_dir() and d.name.startswith("tpm")])
            if tpm_entries:
                data["tpm_present"] = True
                primary = tpm_entries[0]

                # Check major version file if present
                ver_file = primary / "tpm_version_major"
                if ver_file.is_file():
                    try:
                        v = ver_file.read_text(encoding="ascii").strip()
                        if v == "2":
                            data["tpm_version"] = "2.0"
                        elif v == "1":
                            data["tpm_version"] = "1.2"
                    except OSError:
                        pass

                # Check description file if major version not found
                if data["tpm_version"] == "none":
                    desc_file = primary / "device" / "description"
                    if desc_file.is_file():
                        try:
                            desc = desc_file.read_text(encoding="utf-8", errors="replace").strip()
                            if "2.0" in desc:
                                data["tpm_version"] = "2.0"
                            elif "1.2" in desc:
                                data["tpm_version"] = "1.2"
                        except OSError:
                            pass

                # Default to 2.0 on modern Linux kernel if present but version file missing
                if data["tpm_version"] == "none":
                    data["tpm_version"] = "2.0"

        except OSError as err:
            errors.append(f"sysfs_tpm: {err}")
    elif sysfs_tpm_path is not None and not sysfs_tpm_path.exists():
        errors.append(f"sysfs_tpm not found: {sysfs_tpm_path}")

    # Check /dev device nodes
    if dev_dir_path is not None and dev_dir_path.is_dir():
        used_linux_paths = True
        try:
            nodes = []
            for candidate in ("tpm0", "tpmrm0", "tpm1"):
                node_path = dev_dir_path / candidate
                if node_path.exists():
                    nodes.append(f"/dev/{candidate}")
            if nodes:
                data["tpm_present"] = True
                data["device_nodes"] = nodes
                if data["tpm_version"] == "none":
                    data["tpm_version"] = "2.0" if "/dev/tpmrm0" in nodes else "1.2"
        except OSError as err:
            errors.append(f"dev_dir: {err}")

    # Fallback to Windows TBS on Windows host if no Linux fixture passed
    if not used_linux_paths and not errors:
        if platform.system() == "Windows":
            win_info = probe_windows_tpm()
            data["tpm_present"] = win_info["tpm_present"]
            data["tpm_version"] = win_info["tpm_version"]
            data["device_nodes"] = win_info["device_nodes"]
            data["manufacturer"] = win_info["manufacturer"]

    if errors:
        data["status"] = "partial" if data["tpm_present"] else "unreadable"
    else:
        data["status"] = "detected" if data["tpm_present"] else "none"

    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sysfs-tpm", type=Path, default=Path("/sys/class/tpm"), help="Path to /sys/class/tpm")
    parser.add_argument("--dev-dir", type=Path, default=Path("/dev"), help="Path to /dev")
    args = parser.parse_args()

    explicit_args = " ".join(sys.argv)
    sysfs_tpm = args.sysfs_tpm if ("--sysfs-tpm" in explicit_args or args.sysfs_tpm.exists()) else None
    dev_dir = args.dev_dir if ("--dev-dir" in explicit_args or args.dev_dir.exists()) else None

    result = scan_tpm(sysfs_tpm, dev_dir)
    print(json.dumps(result, indent=2))
    return int(bool(result["errors"]))


if __name__ == "__main__":
    raise SystemExit(main())

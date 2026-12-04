#!/usr/bin/env python3
"""SOURCE BUILD: Report firmware type (UEFI/BIOS), Secure Boot, platform size and DMI as JSON."""
import argparse
import json
import os
import platform
import sys
from pathlib import Path


def parse_secure_boot_var(efivars_dir):
    """Probe efivars for SecureBoot status."""
    if not efivars_dir or not efivars_dir.is_dir():
        return "unknown"

    # Search for files starting with SecureBoot-
    for f in efivars_dir.glob("SecureBoot-*"):
        try:
            raw = f.read_bytes()
            # efivars files typically have a 4-byte attribute header followed by data byte
            if len(raw) >= 5:
                val = raw[4]
                return "enabled" if val == 1 else "disabled"
            elif len(raw) == 1:
                return "enabled" if raw[0] == 1 else "disabled"
        except OSError:
            pass

    # Alternative directory /sys/firmware/efi/vars/SecureBoot-*/data
    parent = efivars_dir.parent / "vars"
    if parent.is_dir():
        for f in parent.glob("SecureBoot-*/data"):
            try:
                raw = f.read_bytes()
                if raw and raw[0] == 1:
                    return "enabled"
                return "disabled"
            except OSError:
                pass

    return "unknown"


def scan_dmi_firmware(dmi_dir):
    """Read BIOS vendor, version, and date from sysfs DMI."""
    info = {"vendor": "unknown", "version": "unknown", "release_date": "unknown"}
    if not dmi_dir or not dmi_dir.is_dir():
        return info

    for key, fname in (("vendor", "bios_vendor"), ("version", "bios_version"), ("release_date", "bios_date")):
        f = dmi_dir / fname
        if f.is_file():
            try:
                info[key] = f.read_text(encoding="ascii", errors="replace").strip()
            except OSError:
                pass
    return info


def scan_firmware(sysfs_efi_path=None, sysfs_dmi_path=None, efivars_path=None):
    errors = []
    data = {
        "status": "unknown",
        "firmware_type": "unknown",
        "secure_boot": "unknown",
        "platform_size_bits": None,
        "bios_vendor": "unknown",
        "bios_version": "unknown",
        "bios_release_date": "unknown",
        "errors": errors,
    }

    used_linux_paths = False

    # Check DMI metadata first
    if sysfs_dmi_path is not None and sysfs_dmi_path.is_dir():
        used_linux_paths = True
        dmi_info = scan_dmi_firmware(sysfs_dmi_path)
        data["bios_vendor"] = dmi_info["vendor"]
        data["bios_version"] = dmi_info["version"]
        data["bios_release_date"] = dmi_info["release_date"]
    elif sysfs_dmi_path is not None and not sysfs_dmi_path.exists():
        errors.append(f"sysfs_dmi not found: {sysfs_dmi_path}")

    # Check UEFI vs BIOS
    if sysfs_efi_path is not None and sysfs_efi_path.is_dir():
        used_linux_paths = True
        data["firmware_type"] = "uefi"

        # Check platform size (32-bit vs 64-bit UEFI)
        size_file = sysfs_efi_path / "fw_platform_size"
        if size_file.is_file():
            try:
                data["platform_size_bits"] = int(size_file.read_text(encoding="ascii").strip())
            except (ValueError, OSError):
                pass

        # Check Secure Boot
        ev_dir = efivars_path if (efivars_path is not None and efivars_path.is_dir()) else (sysfs_efi_path / "efivars")
        data["secure_boot"] = parse_secure_boot_var(ev_dir)
    elif sysfs_efi_path is not None and not sysfs_efi_path.exists():
        # If sysfs_dmi exists but sysfs_efi doesn't, it's a Legacy BIOS
        if sysfs_dmi_path is not None and sysfs_dmi_path.is_dir():
            data["firmware_type"] = "bios"
            data["secure_boot"] = "unsupported"
            used_linux_paths = True
        else:
            errors.append(f"sysfs_efi not found: {sysfs_efi_path}")

    # Fallback to Windows APIs / Registry if not using Linux fixtures
    if not used_linux_paths and not errors:
        if platform.system() == "Windows":
            try:
                import ctypes
                from ctypes import wintypes
                # GetFirmwareType: 0=Unknown, 1=BIOS, 2=UEFI, 3=Max
                firmware_type_val = wintypes.DWORD()
                if ctypes.windll.kernel32.GetFirmwareType(ctypes.byref(firmware_type_val)):
                    if firmware_type_val.value == 2:
                        data["firmware_type"] = "uefi"
                    elif firmware_type_val.value == 1:
                        data["firmware_type"] = "bios"
                        data["secure_boot"] = "unsupported"
            except Exception as e:
                errors.append(f"windows_firmware_type: {e}")

            # Check Secure Boot via Registry on Windows
            try:
                import winreg
                key_path = r"SYSTEM\CurrentControlSet\Control\SecureBoot\State"
                with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, key_path) as k:
                    val, _ = winreg.QueryValueEx(k, "UEFISecureBootEnabled")
                    data["secure_boot"] = "enabled" if val == 1 else "disabled"
            except (OSError, FileNotFoundError):
                if data["firmware_type"] == "bios":
                    data["secure_boot"] = "unsupported"

            # Check BIOS metadata via Registry on Windows
            try:
                import winreg
                bios_key = r"HARDWARE\DESCRIPTION\System\BIOS"
                with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, bios_key) as k:
                    try:
                        data["bios_vendor"], _ = winreg.QueryValueEx(k, "BIOSVendor")
                    except OSError:
                        pass
                    try:
                        data["bios_version"], _ = winreg.QueryValueEx(k, "BIOSVersion")
                    except OSError:
                        pass
                    try:
                        data["bios_release_date"], _ = winreg.QueryValueEx(k, "BIOSReleaseDate")
                    except OSError:
                        pass
            except OSError:
                pass

    if errors:
        data["status"] = "partial" if data["firmware_type"] != "unknown" else "unreadable"
    else:
        data["status"] = "detected" if data["firmware_type"] != "unknown" else "none"

    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sysfs-efi", type=Path, default=Path("/sys/firmware/efi"), help="Path to /sys/firmware/efi")
    parser.add_argument("--sysfs-dmi", type=Path, default=Path("/sys/class/dmi/id"), help="Path to /sys/class/dmi/id")
    parser.add_argument("--efivars", type=Path, default=Path("/sys/firmware/efi/efivars"), help="Path to efivars")
    args = parser.parse_args()

    explicit_args = " ".join(sys.argv)
    sysfs_efi = args.sysfs_efi if ("--sysfs-efi" in explicit_args or args.sysfs_efi.exists()) else None
    sysfs_dmi = args.sysfs_dmi if ("--sysfs-dmi" in explicit_args or args.sysfs_dmi.exists()) else None
    efivars = args.efivars if ("--efivars" in explicit_args or args.efivars.exists()) else None

    result = scan_firmware(sysfs_efi, sysfs_dmi, efivars)
    print(json.dumps(result, indent=2))
    return int(bool(result["errors"]))


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""SOURCE BUILD: Report base OS distribution, kernel, architecture and init system as JSON."""
import argparse
import json
import os
import platform
import sys
from pathlib import Path


def parse_os_release(os_release_path):
    """Parse /etc/os-release or compatible fixture key=value pairs."""
    data = {}
    content = os_release_path.read_text(encoding="utf-8", errors="replace")
    for line in content.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip()
        val = val.strip()
        if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
            val = val[1:-1]
        data[key] = val
    return data


def parse_dietpi_version(version_path):
    """Parse DietPi /boot/dietpi/.version file."""
    info = {}
    if version_path and version_path.is_file():
        content = version_path.read_text(encoding="utf-8", errors="replace")
        for line in content.splitlines():
            line = line.strip()
            if "=" in line:
                k, v = line.split("=", 1)
                info[k.strip()] = v.strip()
    return info


def parse_proc_version(version_path):
    """Extract kernel release string from /proc/version or compatible fixture."""
    if version_path and version_path.is_file():
        text = version_path.read_text(encoding="utf-8", errors="replace").strip()
        parts = text.split()
        if len(parts) >= 3 and parts[0] == "Linux" and parts[1] == "version":
            return parts[2]
        elif len(parts) >= 1:
            return parts[0]
    return "unknown"


def detect_init_system(run_systemd_path=None):
    """Detect init system (systemd, sysvinit, openrc, windows_scm)."""
    if run_systemd_path is not None and run_systemd_path.exists():
        return "systemd"
    if platform.system() == "Windows":
        return "windows_scm"
    if Path("/run/systemd/system").exists():
        return "systemd"
    if Path("/sbin/openrc").exists() or Path("/etc/init.d").exists():
        return "sysvinit"
    return "unknown"


def scan_os(os_release_path=None, proc_version_path=None, dietpi_version_path=None, run_systemd_path=None):
    errors = []
    os_data = {
        "status": "unknown",
        "os_family": "unknown",
        "distribution": "unknown",
        "distribution_version": "unknown",
        "codename": "unknown",
        "pretty_name": "unknown",
        "kernel_version": "unknown",
        "architecture": platform.machine() or "unknown",
        "init_system": "unknown",
        "compatibility_profile": "unknown",
        "errors": errors,
    }

    used_release_file = False
    if os_release_path is not None and os_release_path.is_file():
        try:
            rel = parse_os_release(os_release_path)
            used_release_file = True
            os_data["os_family"] = "linux"
            os_data["distribution"] = rel.get("ID", "unknown").lower()
            os_data["distribution_version"] = rel.get("VERSION_ID", rel.get("VERSION", "unknown"))
            os_data["codename"] = rel.get("VERSION_CODENAME", "unknown")
            os_data["pretty_name"] = rel.get("PRETTY_NAME", "unknown")

            # Check for DietPi overlay / indicators
            dietpi_info = parse_dietpi_version(dietpi_version_path)
            if dietpi_info or "dietpi" in os_data["pretty_name"].lower() or "dietpi" in os_data["distribution"]:
                os_data["distribution"] = "dietpi"
                os_data["compatibility_profile"] = "dietpi"
                if "G_DIETPI_VERSION_CORE" in dietpi_info:
                    c = dietpi_info.get("G_DIETPI_VERSION_CORE", "")
                    s = dietpi_info.get("G_DIETPI_VERSION_SUB", "")
                    rc = dietpi_info.get("G_DIETPI_VERSION_RC", "")
                    os_data["distribution_version"] = f"{c}.{s}.{rc}".strip(".")
            elif "ubuntu" in os_data["distribution"]:
                os_data["compatibility_profile"] = "ubuntu"
            elif "debian" in os_data["distribution"] or "debian" in rel.get("ID_LIKE", ""):
                os_data["compatibility_profile"] = "debian"
            else:
                os_data["compatibility_profile"] = os_data["distribution"]
        except OSError as err:
            errors.append(f"os_release: {err}")
    elif os_release_path is not None and not os_release_path.exists():
        errors.append(f"os_release not found: {os_release_path}")

    # Determine kernel version
    if proc_version_path is not None and proc_version_path.is_file():
        try:
            os_data["kernel_version"] = parse_proc_version(proc_version_path)
        except OSError as err:
            errors.append(f"proc_version: {err}")
    elif proc_version_path is not None and not proc_version_path.exists():
        errors.append(f"proc_version not found: {proc_version_path}")
    else:
        os_data["kernel_version"] = platform.release() or "unknown"

    # Determine init system
    os_data["init_system"] = detect_init_system(run_systemd_path)

    # Fallback to host platform APIs if not using fixture / no release file found
    if not used_release_file and not errors:
        sys_name = platform.system()
        if sys_name == "Windows":
            os_data["os_family"] = "windows"
            os_data["distribution"] = "windows"
            os_data["distribution_version"] = platform.release()
            os_data["pretty_name"] = f"Microsoft Windows {platform.release()} (Build {platform.version()})"
            os_data["compatibility_profile"] = "windows_host"
        elif sys_name == "Darwin":
            os_data["os_family"] = "darwin"
            os_data["distribution"] = "macos"
            os_data["distribution_version"] = platform.mac_ver()[0] or platform.release()
            os_data["pretty_name"] = f"macOS {os_data['distribution_version']}"
            os_data["compatibility_profile"] = "macos_host"
        elif sys_name == "Linux":
            # Attempt system /etc/os-release if exists
            std_rel = Path("/etc/os-release")
            if std_rel.is_file():
                return scan_os(std_rel, Path("/proc/version") if Path("/proc/version").exists() else None, Path("/boot/dietpi/.version") if Path("/boot/dietpi/.version").exists() else None)
            os_data["os_family"] = "linux"
            os_data["distribution"] = "generic_linux"
            os_data["pretty_name"] = f"Linux {platform.release()}"
            os_data["compatibility_profile"] = "linux_generic"

    if errors:
        os_data["status"] = "partial" if os_data["distribution"] != "unknown" else "unreadable"
    else:
        os_data["status"] = "detected" if os_data["distribution"] != "unknown" else "none"

    return os_data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--os-release", type=Path, default=Path("/etc/os-release"), help="Path to /etc/os-release")
    parser.add_argument("--proc-version", type=Path, default=Path("/proc/version"), help="Path to /proc/version")
    parser.add_argument("--dietpi-version", type=Path, default=Path("/boot/dietpi/.version"), help="Path to DietPi .version")
    parser.add_argument("--run-systemd", type=Path, default=Path("/run/systemd/system"), help="Path to /run/systemd/system")
    args = parser.parse_args()

    explicit_args = " ".join(sys.argv)
    os_release = args.os_release if ("--os-release" in explicit_args or args.os_release.exists()) else None
    proc_version = args.proc_version if ("--proc-version" in explicit_args or args.proc_version.exists()) else None
    dietpi_version = args.dietpi_version if ("--dietpi-version" in explicit_args or args.dietpi_version.exists()) else None
    run_systemd = args.run_systemd if ("--run-systemd" in explicit_args or args.run_systemd.exists()) else None

    result = scan_os(os_release, proc_version, dietpi_version, run_systemd)
    print(json.dumps(result, indent=2))
    return int(bool(result["errors"]))


if __name__ == "__main__":
    raise SystemExit(main())

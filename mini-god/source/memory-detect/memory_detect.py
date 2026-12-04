#!/usr/bin/env python3
"""SOURCE BUILD: Report system memory, swap and NUMA configuration as JSON."""
import argparse
import json
import os
import platform
import sys
from pathlib import Path


def parse_meminfo(meminfo_path):
    """Parse /proc/meminfo or compatible fixture."""
    data = {}
    content = meminfo_path.read_text(encoding="utf-8", errors="replace")
    for line in content.splitlines():
        if ":" not in line:
            continue
        key, val = [p.strip() for p in line.split(":", 1)]
        # Values usually in kB, e.g. "16281788 kB"
        parts = val.split()
        if parts and parts[0].isdigit():
            num = int(parts[0])
            unit = parts[1].lower() if len(parts) > 1 else "kb"
            if unit == "kb":
                data[key] = num * 1024
            elif unit == "mb":
                data[key] = num * 1024 * 1024
            elif unit == "gb":
                data[key] = num * 1024 * 1024 * 1024
            else:
                data[key] = num
    return data


def scan_memory(meminfo_path=None, sysfs_node_path=None, sysfs_dmi_path=None):
    errors = []
    mem_data = {
        "status": "unknown",
        "ram_total_bytes": 0,
        "ram_total_gib": 0.0,
        "ram_free_bytes": 0,
        "ram_available_bytes": 0,
        "swap_total_bytes": 0,
        "swap_free_bytes": 0,
        "memory_type": "unknown",
        "numa_nodes": 1,
        "numa_memory": [],
        "errors": errors,
    }

    used_meminfo = False
    if meminfo_path is not None and meminfo_path.is_file():
        try:
            parsed = parse_meminfo(meminfo_path)
            used_meminfo = True
            mem_data["ram_total_bytes"] = parsed.get("MemTotal", 0)
            mem_data["ram_free_bytes"] = parsed.get("MemFree", 0)
            mem_data["ram_available_bytes"] = parsed.get(
                "MemAvailable", parsed.get("MemFree", 0)
            )
            mem_data["swap_total_bytes"] = parsed.get("SwapTotal", 0)
            mem_data["swap_free_bytes"] = parsed.get("SwapFree", 0)
        except OSError as err:
            errors.append(f"meminfo: {err}")
    elif meminfo_path is not None and not meminfo_path.exists():
        errors.append(f"meminfo not found: {meminfo_path}")

    # Inspect NUMA node memory if sysfs_node_path is available
    if sysfs_node_path is not None and sysfs_node_path.is_dir():
        try:
            node_dirs = sorted(
                [
                    d
                    for d in sysfs_node_path.iterdir()
                    if d.is_dir() and d.name.startswith("node") and d.name[4:].isdigit()
                ],
                key=lambda x: int(x.name[4:]),
            )
            if node_dirs:
                mem_data["numa_nodes"] = len(node_dirs)
                for nd in node_dirs:
                    ninfo = nd / "meminfo"
                    entry = {"node_id": int(nd.name[4:]), "ram_total_bytes": 0}
                    if ninfo.is_file():
                        try:
                            nparsed = parse_meminfo(ninfo)
                            entry["ram_total_bytes"] = nparsed.get(
                                f"Node {entry['node_id']} MemTotal",
                                nparsed.get("MemTotal", 0),
                            )
                        except OSError:
                            pass
                    mem_data["numa_memory"].append(entry)
        except OSError as err:
            errors.append(f"sysfs_node: {err}")

    # Inspect memory type from DMI / sysfs if available
    if sysfs_dmi_path is not None and sysfs_dmi_path.is_dir():
        try:
            type_file = sysfs_dmi_path / "type"
            if type_file.is_file():
                mem_data["memory_type"] = type_file.read_text(
                    encoding="ascii"
                ).strip()
        except OSError:
            pass

    # Fallback to Windows / POSIX APIs if meminfo was not read and no errors
    if mem_data["ram_total_bytes"] == 0 and not errors:
        if platform.system() == "Windows":
            try:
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
                if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stat)):
                    mem_data["ram_total_bytes"] = int(stat.ullTotalPhys)
                    mem_data["ram_available_bytes"] = int(stat.ullAvailPhys)
                    mem_data["ram_free_bytes"] = int(stat.ullAvailPhys)
                    mem_data["swap_total_bytes"] = int(stat.ullTotalPageFile)
                    mem_data["swap_free_bytes"] = int(stat.ullAvailPageFile)
            except Exception as e:
                errors.append(f"windows_memory: {e}")
        elif hasattr(os, "sysconf"):
            try:
                pages = os.sysconf("SC_PHYS_PAGES")
                page_size = os.sysconf("SC_PAGE_SIZE")
                if pages > 0 and page_size > 0:
                    mem_data["ram_total_bytes"] = int(pages) * int(page_size)
            except (ValueError, OSError):
                pass

    if mem_data["ram_total_bytes"] > 0:
        mem_data["ram_total_gib"] = round(
            mem_data["ram_total_bytes"] / (1024 ** 3), 2
        )

    if errors:
        mem_data["status"] = (
            "partial" if mem_data["ram_total_bytes"] > 0 else "unreadable"
        )
    else:
        mem_data["status"] = (
            "detected" if mem_data["ram_total_bytes"] > 0 else "none"
        )

    return mem_data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--meminfo",
        type=Path,
        default=Path("/proc/meminfo"),
        help="Path to /proc/meminfo",
    )
    parser.add_argument(
        "--sysfs-node",
        type=Path,
        default=Path("/sys/devices/system/node"),
        help="Path to sysfs NUMA root",
    )
    parser.add_argument(
        "--sysfs-dmi",
        type=Path,
        default=Path("/sys/devices/virtual/dmi/id"),
        help="Path to sysfs DMI root",
    )
    args = parser.parse_args()

    explicit_args = " ".join(sys.argv)
    meminfo = (
        args.meminfo
        if ("--meminfo" in explicit_args or args.meminfo.exists())
        else None
    )
    sysfs_node = (
        args.sysfs_node
        if ("--sysfs-node" in explicit_args or args.sysfs_node.exists())
        else None
    )
    sysfs_dmi = (
        args.sysfs_dmi
        if ("--sysfs-dmi" in explicit_args or args.sysfs_dmi.exists())
        else None
    )

    result = scan_memory(meminfo, sysfs_node, sysfs_dmi)
    print(json.dumps(result, indent=2))
    return int(bool(result["errors"]))


if __name__ == "__main__":
    raise SystemExit(main())

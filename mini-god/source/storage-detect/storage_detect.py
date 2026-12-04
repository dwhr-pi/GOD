#!/usr/bin/env python3
"""SOURCE BUILD: Report block devices, partition tables and filesystems as JSON."""
import argparse
import json
import os
import platform
import shutil
import string
import sys
from pathlib import Path


def classify_media_type(device_name, rotational=None, removable=False):
    """Determine media type (NVMe, SSD, HDD, eMMC/SD, USB)."""
    name = device_name.lower()
    if name.startswith("nvme"):
        return "NVMe"
    elif name.startswith("mmcblk"):
        return "eMMC/SD"
    elif removable:
        return "Removable/USB"
    elif rotational == 0:
        return "SSD"
    elif rotational == 1:
        return "HDD"
    return "Unknown"


def scan_sysfs_block(sysfs_block_path):
    """Scan block devices under /sys/class/block or /sys/block."""
    disks = []
    errors = []
    try:
        entries = sorted(sysfs_block_path.iterdir())
    except OSError as err:
        return [], [f"sysfs_block: {err}"]

    for entry in entries:
        # Ignore partition subentries at top-level if parent exists
        name = entry.name
        # Look for whole disks (e.g. sda, nvme0n1, mmcblk0)
        # In /sys/class/block or /sys/block, partitions have a 'partition' file
        is_partition = (entry / "partition").is_file()
        if is_partition:
            continue

        size_file = entry / "size"
        if not size_file.is_file():
            continue

        try:
            sectors = int(size_file.read_text(encoding="ascii").strip())
            total_bytes = sectors * 512
            total_gib = round(total_bytes / (1024 ** 3), 2)
        except (ValueError, OSError) as err:
            errors.append(f"{name}/size: {err}")
            continue

        rotational = None
        rot_file = entry / "queue" / "rotational"
        if rot_file.is_file():
            try:
                rotational = int(rot_file.read_text(encoding="ascii").strip())
            except (ValueError, OSError):
                pass

        removable = False
        rem_file = entry / "removable"
        if rem_file.is_file():
            try:
                removable = rem_file.read_text(encoding="ascii").strip() == "1"
            except (ValueError, OSError):
                pass

        ro = False
        ro_file = entry / "ro"
        if ro_file.is_file():
            try:
                ro = ro_file.read_text(encoding="ascii").strip() == "1"
            except (ValueError, OSError):
                pass

        media_type = classify_media_type(name, rotational, removable)

        # Detect partitions
        partitions = []
        for part_entry in sorted(entry.iterdir()):
            if (part_entry / "partition").is_file():
                part_name = part_entry.name
                part_bytes = 0
                part_size_file = part_entry / "size"
                if part_size_file.is_file():
                    try:
                        part_sectors = int(part_size_file.read_text(encoding="ascii").strip())
                        part_bytes = part_sectors * 512
                    except (ValueError, OSError):
                        pass
                partitions.append({
                    "name": part_name,
                    "bytes": part_bytes,
                    "gib": round(part_bytes / (1024 ** 3), 2),
                })

        disks.append({
            "name": name,
            "type": media_type,
            "rotational": rotational,
            "removable": removable,
            "read_only": ro,
            "total_bytes": total_bytes,
            "total_gib": total_gib,
            "partitions": partitions,
        })

    return disks, errors


def parse_proc_mounts(mounts_path):
    """Parse /proc/mounts or compatible fixture."""
    mounts = []
    errors = []
    try:
        content = mounts_path.read_text(encoding="utf-8", errors="replace")
        for line in content.splitlines():
            parts = line.split()
            if len(parts) >= 3:
                device, mount_point, fstype = parts[0], parts[1], parts[2]
                # Filter out pseudo filesystems
                if fstype in ("proc", "sysfs", "devpts", "tmpfs", "cgroup", "pstore", "bpf", "tracefs", "securityfs", "debugfs", "configfs"):
                    continue
                mount_entry = {
                    "device": device,
                    "mount_point": mount_point,
                    "filesystem": fstype,
                }
                # Probe disk usage if mount point exists
                if os.path.exists(mount_point):
                    try:
                        u = shutil.disk_usage(mount_point)
                        mount_entry["total_bytes"] = u.total
                        mount_entry["free_bytes"] = u.free
                        mount_entry["free_gib"] = round(u.free / (1024 ** 3), 2)
                    except OSError:
                        pass
                mounts.append(mount_entry)
    except OSError as err:
        errors.append(f"mounts: {err}")
    return mounts, errors


def scan_storage(sysfs_block_path=None, mounts_path=None):
    errors = []
    storage_data = {
        "status": "unknown",
        "disks": [],
        "mounts": [],
        "errors": errors,
    }

    if sysfs_block_path is not None and sysfs_block_path.is_dir():
        disks, d_errors = scan_sysfs_block(sysfs_block_path)
        storage_data["disks"] = disks
        errors.extend(d_errors)
    elif sysfs_block_path is not None and not sysfs_block_path.exists():
        errors.append(f"sysfs_block not found: {sysfs_block_path}")

    if mounts_path is not None and mounts_path.is_file():
        mounts, m_errors = parse_proc_mounts(mounts_path)
        storage_data["mounts"] = mounts
        errors.extend(m_errors)
    elif mounts_path is not None and not mounts_path.exists():
        errors.append(f"mounts not found: {mounts_path}")

    # Fallback to host drive enumeration if no explicit sysfs block provided
    if not storage_data["disks"] and not errors:
        if platform.system() == "Windows":
            disks = []
            for letter in string.ascii_uppercase:
                drive = f"{letter}:\\"
                if os.path.exists(drive):
                    try:
                        u = shutil.disk_usage(drive)
                        disks.append({
                            "name": drive,
                            "type": "LogicalDrive",
                            "total_bytes": u.total,
                            "total_gib": round(u.total / (1024 ** 3), 2),
                            "free_bytes": u.free,
                            "free_gib": round(u.free / (1024 ** 3), 2),
                            "partitions": [],
                        })
                    except OSError:
                        pass
            storage_data["disks"] = disks
        else:
            # POSIX root fallback
            if os.path.exists("/"):
                try:
                    u = shutil.disk_usage("/")
                    storage_data["disks"].append({
                        "name": "/",
                        "type": "FilesystemRoot",
                        "total_bytes": u.total,
                        "total_gib": round(u.total / (1024 ** 3), 2),
                        "free_bytes": u.free,
                        "free_gib": round(u.free / (1024 ** 3), 2),
                        "partitions": [],
                    })
                except OSError:
                    pass

    if errors:
        storage_data["status"] = "partial" if storage_data["disks"] else "unreadable"
    else:
        storage_data["status"] = "detected" if storage_data["disks"] else "none"

    return storage_data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sysfs-block", type=Path, default=Path("/sys/class/block"), help="Path to /sys/class/block or /sys/block")
    parser.add_argument("--mounts", type=Path, default=Path("/proc/mounts"), help="Path to /proc/mounts")
    args = parser.parse_args()

    explicit_args = " ".join(sys.argv)
    sysfs_block = args.sysfs_block if ("--sysfs-block" in explicit_args or args.sysfs_block.exists()) else None
    mounts = args.mounts if ("--mounts" in explicit_args or args.mounts.exists()) else None

    result = scan_storage(sysfs_block, mounts)
    print(json.dumps(result, indent=2))
    return int(bool(result["errors"]))


if __name__ == "__main__":
    raise SystemExit(main())

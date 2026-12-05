#!/usr/bin/env python3
"""SOURCE BUILD: GOD Storage & Partitioning Engine (Phase 3).

Calculates safe, deterministic partition layouts (ESP, Root, Swap, Recovery)
with strict host-protection safeguards, dry-run simulation, and command emission.
"""
import argparse
import json
import os
import platform
import sys
from pathlib import Path

# Minimum size requirements (in MiB)
MIN_DISK_MIB = 14336       # 14 GiB absolute minimum for GOD (16 GB Stick)
DEFAULT_ESP_MIB = 512      # EFI System Partition (FAT32)
MIN_ROOT_MIB = 8192        # Root filesystem (ext4)
DEFAULT_SWAP_MIB = 2048    # Swap space
DEFAULT_RECOVERY_MIB = 4096  # GOD Recovery & Offline-Repo partition


class StorageEngineError(Exception):
    """Base exception for storage engine violations."""


class HostProtectionError(StorageEngineError):
    """Raised when an operation targets protected host storage."""


def verify_target_safety(target_disk_name, allow_host=False):
    """Verify that target_disk_name is not the primary host system drive."""
    if allow_host:
        return True

    target = str(target_disk_name).strip().lower()
    # Windows host protection
    if platform.system() == "Windows":
        sys_drive = os.environ.get("SystemDrive", "C:").lower()
        if target.startswith(sys_drive) or target in ("c:", "c:\\", "c", "physicaldrive0"):
            raise HostProtectionError(
                f"SAFETY BLOCK: Refusing to target active Windows host system disk: '{target_disk_name}'. "
                "Target an external USB drive, virtual disk, or set dry_run=True."
            )

    # POSIX / Linux host protection
    if target in ("/", "/dev/sda", "/dev/nvme0n1", "/dev/vda") and not os.environ.get("GOD_TEST_ENV"):
        # Check if target matches root mount
        try:
            with open("/proc/mounts", "r", encoding="utf-8") as f:
                for line in f:
                    parts = line.split()
                    if len(parts) >= 2 and parts[1] == "/":
                        root_dev = parts[0]
                        if root_dev.startswith(target):
                            raise HostProtectionError(
                                f"SAFETY BLOCK: Refusing to target active root disk: '{target_disk_name}'."
                            )
        except OSError:
            pass

    return True


def plan_partition_layout(disk_size_bytes, firmware_type="uefi", ram_size_bytes=None):
    """Calculate deterministic partition boundaries and filesystem allocations.

    Layout (UEFI / GPT):
      1. ESP (FAT32, 512 MiB, boot/esp)
      2. Swap (swap, 2 - 8 GiB based on RAM)
      3. Recovery (ext4, 4 GiB, god_recovery)
      4. Root (ext4/btrfs, remaining space, min 8 GiB)

    Layout (Legacy BIOS / MBR):
      1. Boot (ext4, 512 MiB, bootable)
      2. Swap (swap)
      3. Recovery (ext4, 4 GiB)
      4. Root (ext4, remaining space)
    """
    total_mib = disk_size_bytes // (1024 * 1024)
    if total_mib < MIN_DISK_MIB:
        raise StorageEngineError(
            f"Disk size ({total_mib} MiB) is smaller than minimum required ({MIN_DISK_MIB} MiB)."
        )

    # Calculate swap: 1x RAM up to 4GB, or fixed 2GB if RAM unknown
    if ram_size_bytes:
        ram_mib = ram_size_bytes // (1024 * 1024)
        swap_mib = min(max(1024, ram_mib // 2), 8192)
    else:
        swap_mib = DEFAULT_SWAP_MIB

    esp_mib = DEFAULT_ESP_MIB
    recovery_mib = DEFAULT_RECOVERY_MIB
    fixed_overhead = esp_mib + swap_mib + recovery_mib + 10  # 10 MiB alignment padding

    root_mib = total_mib - fixed_overhead
    if root_mib < MIN_ROOT_MIB:
        # Scale down swap and recovery if disk is tight (e.g. 16GB stick)
        swap_mib = 1024
        recovery_mib = 3072
        root_mib = total_mib - (esp_mib + swap_mib + recovery_mib + 10)

    is_uefi = firmware_type.lower() == "uefi"
    table_type = "gpt" if is_uefi else "mbr"

    partitions = []
    current_offset_mib = 1  # 1 MiB alignment start

    # Partition 1: ESP or BIOS-Boot
    p1 = {
        "number": 1,
        "label": "GOD_ESP" if is_uefi else "GOD_BOOT",
        "filesystem": "vfat" if is_uefi else "ext4",
        "mount_point": "/boot/efi" if is_uefi else "/boot",
        "start_mib": current_offset_mib,
        "size_mib": esp_mib,
        "end_mib": current_offset_mib + esp_mib,
        "flags": ["boot", "esp"] if is_uefi else ["boot"],
    }
    partitions.append(p1)
    current_offset_mib = p1["end_mib"]

    # Partition 2: Swap
    p2 = {
        "number": 2,
        "label": "GOD_SWAP",
        "filesystem": "swap",
        "mount_point": "none",
        "start_mib": current_offset_mib,
        "size_mib": swap_mib,
        "end_mib": current_offset_mib + swap_mib,
        "flags": ["swap"],
    }
    partitions.append(p2)
    current_offset_mib = p2["end_mib"]

    # Partition 3: Recovery
    p3 = {
        "number": 3,
        "label": "GOD_RECOVERY",
        "filesystem": "ext4",
        "mount_point": "/recovery",
        "start_mib": current_offset_mib,
        "size_mib": recovery_mib,
        "end_mib": current_offset_mib + recovery_mib,
        "flags": [],
    }
    partitions.append(p3)
    current_offset_mib = p3["end_mib"]

    # Partition 4: Root
    p4 = {
        "number": 4,
        "label": "GOD_ROOT",
        "filesystem": "ext4",
        "mount_point": "/",
        "start_mib": current_offset_mib,
        "size_mib": root_mib,
        "end_mib": current_offset_mib + root_mib,
        "flags": [],
    }
    partitions.append(p4)

    return {
        "table_type": table_type,
        "firmware_type": "uefi" if is_uefi else "bios",
        "disk_size_bytes": disk_size_bytes,
        "disk_size_gib": round(disk_size_bytes / (1024 ** 3), 2),
        "partitions": partitions,
    }


def generate_partition_commands(plan, target_device):
    """Generate shell/parted commands for automated execution on Linux."""
    dev = str(target_device)
    table = plan["table_type"]
    cmds = [
        f"# GOD Partitioning Script for {dev} ({table.upper()})",
        f"parted -s {dev} mklabel {table}",
    ]
    for p in plan["partitions"]:
        start = f"{p['start_mib']}MiB"
        end = f"{p['end_mib']}MiB"
        fs = "fat32" if p["filesystem"] == "vfat" else p["filesystem"]
        if fs == "swap":
            fs = "linux-swap"
        cmds.append(f"parted -s {dev} mkpart {p['label']} {fs} {start} {end}")
        for flag in p["flags"]:
            cmds.append(f"parted -s {dev} set {p['number']} {flag} on")

    return cmds


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--disk-size-gib", type=float, default=16.0, help="Target disk capacity in GiB")
    parser.add_argument("--firmware", choices=["uefi", "bios"], default="uefi", help="Target firmware type")
    parser.add_argument("--target-device", default="/dev/sdb", help="Target device node for command emission")
    parser.add_argument("--dry-run", action="store_true", default=True, help="Simulate layout without disk modifications")
    args = parser.parse_args()

    size_bytes = int(args.disk_size_gib * 1024 * 1024 * 1024)

    # Strict safety check
    verify_target_safety(args.target_device, allow_host=False)

    plan = plan_partition_layout(size_bytes, firmware_type=args.firmware)
    cmds = generate_partition_commands(plan, args.target_device)

    output = {
        "dry_run": args.dry_run,
        "target_device": args.target_device,
        "plan": plan,
        "execution_commands": cmds,
    }

    print(json.dumps(output, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())

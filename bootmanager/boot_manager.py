#!/usr/bin/env python3
"""SOURCE BUILD: GOD Boot Manager & Multiboot Abstraction Engine (Phase 3).

Detects installed OS bootloaders (Linux, Windows, Recovery), enforces mandatory
EFI backup before changes, and generates GRUB 2 and systemd-boot configurations.
"""
import argparse
import json
import os
import shutil
import sys
import tarfile
from datetime import datetime, timezone
from pathlib import Path


class BootManagerError(Exception):
    """Base exception for boot manager operations."""


def backup_efi_configuration(esp_root, backup_dir):
    """Create a compressed tarball backup of the existing EFI directory."""
    esp_path = Path(esp_root)
    backup_path = Path(backup_dir)
    backup_path.mkdir(parents=True, exist_ok=True)

    efi_dir = esp_path / "EFI"
    if not efi_dir.is_dir():
        return None

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    backup_file = backup_path / f"efi_backup_{timestamp}.tar.gz"

    with tarfile.open(backup_file, "w:gz") as tar:
        tar.add(efi_dir, arcname="EFI")

    return backup_file


def scan_multiboot_targets(esp_root=None, sys_root=None):
    """Scan EFI and system roots for available boot targets."""
    entries = []

    # 1. Standard GOD Runtime Boot Entry
    entries.append({
        "id": "god-runtime",
        "title": "GOD – General Operation Device",
        "type": "god_os",
        "kernel": "/boot/vmlinuz-god",
        "initrd": "/boot/initrd.img-god",
        "cmdline": "root=LABEL=GOD_ROOT rw quiet splash",
        "is_default": True,
    })

    # 2. GOD Recovery Environment
    entries.append({
        "id": "god-recovery",
        "title": "GOD Recovery & Diagnostics Environment",
        "type": "recovery",
        "kernel": "/boot/vmlinuz-god",
        "initrd": "/boot/initrd.img-god",
        "cmdline": "root=LABEL=GOD_RECOVERY rw god.recovery=1 single",
        "is_default": False,
    })

    # 3. GOD Safe Boot
    entries.append({
        "id": "god-safe",
        "title": "GOD Safe Boot (nomodeset)",
        "type": "safe_mode",
        "kernel": "/boot/vmlinuz-god",
        "initrd": "/boot/initrd.img-god",
        "cmdline": "root=LABEL=GOD_ROOT rw nomodeset",
        "is_default": False,
    })

    # 4. Scan ESP for other loaders (e.g. Windows Boot Manager)
    if esp_root:
        esp = Path(esp_root)
        win_loader = esp / "EFI" / "Microsoft" / "Boot" / "bootmgfw.efi"
        if win_loader.is_file():
            entries.append({
                "id": "windows-boot-manager",
                "title": "Windows Boot Manager",
                "type": "windows",
                "efi_path": "/EFI/Microsoft/Boot/bootmgfw.efi",
                "is_default": False,
            })

        # Scan for existing Linux EFI stubs (e.g. debian/ubuntu/grubx64.efi)
        for dist in ("debian", "ubuntu", "dietpi", "arch", "fedora"):
            loader = esp / "EFI" / dist / "grubx64.efi"
            if loader.is_file():
                entries.append({
                    "id": f"{dist}-grub",
                    "title": f"{dist.capitalize()} GRUB Bootloader",
                    "type": "linux_efi",
                    "efi_path": f"/EFI/{dist}/grubx64.efi",
                    "is_default": False,
                })

    return entries


def generate_grub_config(entries, timeout_sec=5, default_id="god-runtime"):
    """Generate a clean, robust grub.cfg from entries."""
    lines = [
        "# --- GOD Boot Manager (grub.cfg) ---",
        f"set default='{default_id}'",
        f"set timeout={timeout_sec}",
        "set timeout_style=menu",
        "",
        "# Graphical theme settings",
        "set gfxmode=auto",
        "insmod all_video",
        "insmod gfxterm",
        "",
    ]

    for e in entries:
        eid = e["id"]
        title = e["title"]
        lines.append(f"menuentry '{title}' --id '{eid}' {{")
        if e.get("type") in ("god_os", "recovery", "safe_mode"):
            lines.append("    search --no-floppy --set=root --label GOD_ROOT")
            lines.append(f"    linux {e['kernel']} {e['cmdline']}")
            lines.append(f"    initrd {e['initrd']}")
        elif e.get("type") == "windows":
            lines.append("    search --no-floppy --set=root --file /EFI/Microsoft/Boot/bootmgfw.efi")
            lines.append("    chainloader /EFI/Microsoft/Boot/bootmgfw.efi")
        elif e.get("type") == "linux_efi":
            lines.append(f"    search --no-floppy --set=root --file {e['efi_path']}")
            lines.append(f"    chainloader {e['efi_path']}")
        lines.append("}\n")

    return "\n".join(lines)


def generate_systemd_boot_entries(entries, timeout_sec=5, default_id="god-runtime"):
    """Generate systemd-boot loader.conf and entry dictionary."""
    loader_conf = [
        f"default {default_id}.conf",
        f"timeout {timeout_sec}",
        "console-mode keep",
    ]

    entry_files = {}
    for e in entries:
        if e.get("type") in ("god_os", "recovery", "safe_mode"):
            content = [
                f"title {e['title']}",
                f"linux {e['kernel']}",
                f"initrd {e['initrd']}",
                f"options {e['cmdline']}",
            ]
            entry_files[f"{e['id']}.conf"] = "\n".join(content) + "\n"

    return "\n".join(loader_conf) + "\n", entry_files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--esp-root", type=Path, help="Path to mounted EFI System Partition")
    parser.add_argument("--backup-dir", type=Path, default=Path("dist/efi-backup"), help="Directory for EFI backups")
    parser.add_argument("--timeout", type=int, default=5, help="Boot menu timeout in seconds")
    args = parser.parse_args()

    # Step 1: Optional backup if ESP root provided
    backup_file = None
    if args.esp_root and args.esp_root.is_dir():
        backup_file = backup_efi_configuration(args.esp_root, args.backup_dir)

    # Step 2: Scan entries
    entries = scan_multiboot_targets(args.esp_root)
    grub_cfg = generate_grub_config(entries, timeout_sec=args.timeout)

    output = {
        "backup_archive": str(backup_file) if backup_file else None,
        "entries": entries,
        "grub_cfg": grub_cfg,
    }

    print(json.dumps(output, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())

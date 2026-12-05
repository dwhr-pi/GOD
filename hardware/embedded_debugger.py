#!/usr/bin/env python3
"""SOURCE BUILD: GOD Embedded Debugger & Hardware Intelligence (Phase 10, REQ-0120 & REQ-0121).

Provides embedded hardware debugging and emulation tooling (OpenOCD, GDB-multiarch,
QEMU, eBPF tracing).
Enforces the JARVIS Security Policy (REQ-0121): Default strictly READ-ONLY;
write actions (flash firmware, write memory, set registers, erase) require explicit
user authorization.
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
DEFAULT_CONFIG_FILE = REPO_ROOT / "dist" / "hardware" / "embedded_debug_config.json"
DEFAULT_AUDIT_LOG = REPO_ROOT / "dist" / "hardware" / "debug_audit.log"

TARGET_PROFILES = {
    "stm32f4": {
        "name": "STM32F4 Discovery / BlackPill",
        "arch": "arm-cortex-m4",
        "interface": "stlink",
        "openocd_target": "target/stm32f4x.cfg",
        "flash_base": "0x08000000",
        "ram_base": "0x20000000",
        "ram_size_kb": 128,
        "gdb_port": 3333,
    },
    "rp2040": {
        "name": "Raspberry Pi Pico (RP2040)",
        "arch": "arm-cortex-m0plus",
        "interface": "picoprobe",
        "openocd_target": "target/rp2040.cfg",
        "flash_base": "0x10000000",
        "ram_base": "0x20000000",
        "ram_size_kb": 264,
        "gdb_port": 3333,
    },
    "esp32": {
        "name": "Espressif ESP32",
        "arch": "xtensa-lx6",
        "interface": "ftdi/esp32_devkitj_v1",
        "openocd_target": "target/esp32.cfg",
        "flash_base": "0x40000000",
        "ram_base": "0x3FFB0000",
        "ram_size_kb": 320,
        "gdb_port": 3333,
    },
    "riscv32_qemu": {
        "name": "RISC-V 32-bit Virt Emulation",
        "arch": "riscv32",
        "runner": "qemu-system-riscv32",
        "qemu_machine": "virt",
        "gdb_port": 1234,
    },
}

EBPF_PROFILES = {
    "syscall_latency": {
        "name": "eBPF System Call Latency Tracer",
        "type": "tracepoint",
        "target": "raw_syscalls:sys_enter",
        "safe_read_only": True,
    },
    "block_io_trace": {
        "name": "eBPF Block Device I/O Tracer",
        "type": "kprobe",
        "target": "blk_account_io_done",
        "safe_read_only": True,
    },
}


class EmbeddedDebugError(Exception):
    """Base exception for embedded debugging operations."""


class DebugSecurityViolationError(EmbeddedDebugError):
    """Raised when an unapproved write/flash operation violates REQ-0121."""


class EmbeddedDebugManager:
    def __init__(self, config_file=None, audit_log=None):
        self.config_file = Path(config_file) if config_file else DEFAULT_CONFIG_FILE
        self.audit_log = Path(audit_log) if audit_log else DEFAULT_AUDIT_LOG

        self.config_file.parent.mkdir(parents=True, exist_ok=True)
        self.audit_log.parent.mkdir(parents=True, exist_ok=True)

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
            "default_mode": "READ_ONLY",
            "active_target": "stm32f4",
            "openocd_path": "openocd",
            "gdb_multiarch_path": "gdb-multiarch",
            "qemu_arm_path": "qemu-system-arm",
            "qemu_riscv_path": "qemu-system-riscv32",
            "targets": TARGET_PROFILES,
            "ebpf_profiles": EBPF_PROFILES,
        }

    def _log_audit(self, action, target, access_level, status, details=""):
        """Logs all debugging and hardware intelligence operations per REQ-0121."""
        entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "action": action,
            "target": target,
            "access_level": access_level,
            "status": status,
            "details": details,
        }
        with open(self.audit_log, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry) + "\n")

    def list_targets(self):
        """Lists all supported microcontrollers, embedded boards, and QEMU targets."""
        self._log_audit("list_targets", "all", "READ_ONLY", "SUCCESS")
        return list(self.config.get("targets", {}).values())

    def generate_openocd_server_command(self, target_id="stm32f4", gdb_port=3333):
        """Generates OpenOCD server command for hardware in-circuit debugging."""
        targets = self.config.get("targets", {})
        if target_id not in targets:
            raise EmbeddedDebugError(f"Unbekanntes Ziel: {target_id}")

        tgt = targets[target_id]
        if "interface" not in tgt:
            raise EmbeddedDebugError(f"Ziel {target_id} verwendet keinen OpenOCD-Server.")

        cmd_args = [
            self.config.get("openocd_path", "openocd"),
            "-f", f"interface/{tgt['interface']}.cfg",
            "-f", tgt["openocd_target"],
            "-c", f"gdb_port {gdb_port}",
        ]

        self._log_audit("generate_openocd_cmd", target_id, "READ_ONLY", "SUCCESS")
        return {
            "target": target_id,
            "action": "openocd_server",
            "args": cmd_args,
            "command_string": " ".join(cmd_args),
            "gdb_port": gdb_port,
        }

    def generate_gdb_attach_command(self, target_id="stm32f4", elf_binary=None, host="localhost", port=3333):
        """Generates GDB-multiarch command to attach to target OpenOCD/QEMU server."""
        cmd_args = [self.config.get("gdb_multiarch_path", "gdb-multiarch")]
        if elf_binary:
            cmd_args.append(str(Path(elf_binary).resolve()))

        cmd_args.extend([
            "-ex", f"target extended-remote {host}:{port}",
            "-ex", "monitor reset halt",
        ])

        self._log_audit("generate_gdb_attach", target_id, "READ_ONLY", "SUCCESS")
        return {
            "target": target_id,
            "action": "gdb_attach",
            "args": cmd_args,
            "command_string": " ".join(f'"{a}"' if " " in a else a for a in cmd_args),
        }

    def generate_qemu_emulation_command(self, target_id="riscv32_qemu", kernel_bin=None, gdb_port=1234):
        """Generates QEMU bare-metal emulation command with paused GDB listening socket."""
        targets = self.config.get("targets", {})
        if target_id not in targets:
            raise EmbeddedDebugError(f"Unbekanntes Ziel: {target_id}")

        tgt = targets[target_id]
        runner = tgt.get("runner", "qemu-system-riscv32")
        machine = tgt.get("qemu_machine", "virt")

        cmd_args = [
            runner,
            "-M", machine,
            "-nographic",
            "-s", "-S",  # Wait for GDB on default port 1234
        ]
        if kernel_bin:
            cmd_args.extend(["-kernel", str(Path(kernel_bin).resolve())])

        self._log_audit("generate_qemu_emulation", target_id, "READ_ONLY", "SUCCESS")
        return {
            "target": target_id,
            "runner": runner,
            "args": cmd_args,
            "command_string": " ".join(cmd_args),
            "gdb_port": gdb_port,
        }

    # === REQ-0121 JARVIS Security Policy Enforcement ===

    def inspect_memory_read_only(self, target_id, address_hex, size_bytes=64):
        """Inspects target memory non-destructively in READ-ONLY mode."""
        self._log_audit("inspect_memory", target_id, "READ_ONLY", "SUCCESS", f"addr={address_hex}, size={size_bytes}")
        return {
            "target": target_id,
            "access_level": "READ_ONLY",
            "address": address_hex,
            "size_bytes": size_bytes,
            "status": "APPROVED",
            "gdb_eval_command": f"x/{size_bytes}xb {address_hex}",
        }

    def flash_firmware(self, target_id, firmware_bin, confirmed=False):
        """Flashes firmware to microcontroller flash memory. REQUIRES EXPLICIT USER APPROVAL (REQ-0121)."""
        if not confirmed:
            self._log_audit(
                "flash_firmware", target_id, "READ_WRITE", "BLOCKED",
                "Explicit user confirmation missing per REQ-0121."
            )
            raise DebugSecurityViolationError(
                f"Sicherheitsblockade (REQ-0121): Schreibzugriff 'flash_firmware' auf {target_id} verweigert. "
                "Der JARVIS Debugging Agent laeuft standardmaessig strikt lesend. "
                "Schreiboperationen und Flash-Vorgaenge erfordern die explizite Bestaetigung (confirmed=True)."
            )

        targets = self.config.get("targets", {})
        if target_id not in targets:
            raise EmbeddedDebugError(f"Ziel nicht gefunden: {target_id}")

        tgt = targets[target_id]
        flash_base = tgt.get("flash_base", "0x08000000")

        openocd_cmd = [
            self.config.get("openocd_path", "openocd"),
            "-f", f"interface/{tgt.get('interface', 'stlink')}.cfg",
            "-f", tgt.get("openocd_target", ""),
            "-c", "init",
            "-c", "reset halt",
            "-c", f"program {firmware_bin} verify reset exit {flash_base}",
        ]

        self._log_audit("flash_firmware", target_id, "READ_WRITE", "APPROVED", f"file={firmware_bin}")
        return {
            "target": target_id,
            "access_level": "READ_WRITE",
            "status": "AUTHORIZED",
            "flash_base": flash_base,
            "command_string": " ".join(f'"{a}"' if " " in a else a for a in openocd_cmd),
        }

    def list_ebpf_profiles(self):
        """Lists available safe read-only eBPF kernel tracing profiles."""
        self._log_audit("list_ebpf", "kernel", "READ_ONLY", "SUCCESS")
        return list(self.config.get("ebpf_profiles", {}).values())


def main():
    parser = argparse.ArgumentParser(
        description="GOD Embedded Debugger & Hardware Intelligence Engine (OpenOCD, GDB, QEMU, eBPF)"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # list-targets
    subparsers.add_parser("list-targets", help="List supported embedded target platforms")

    # openocd-cmd
    ocd_p = subparsers.add_parser("openocd-cmd", help="Generate OpenOCD server command")
    ocd_p.add_argument("target", help="Target ID (e.g. stm32f4, rp2040, esp32)")

    # gdb-cmd
    gdb_p = subparsers.add_parser("gdb-cmd", help="Generate GDB attach command")
    gdb_p.add_argument("target", help="Target ID")
    gdb_p.add_argument("--elf", default=None, help="ELF binary path")

    # qemu-cmd
    qemu_p = subparsers.add_parser("qemu-cmd", help="Generate QEMU emulation command")
    qemu_p.add_argument("target", default="riscv32_qemu", nargs="?", help="Target ID")

    # read-mem
    mem_p = subparsers.add_parser("read-mem", help="Generate non-destructive read memory command")
    mem_p.add_argument("target", help="Target ID")
    mem_p.add_argument("address", help="Hex address (e.g. 0x20000000)")

    # flash
    flash_p = subparsers.add_parser("flash", help="Flash firmware (Requires approval)")
    flash_p.add_argument("target", help="Target ID")
    flash_p.add_argument("binary", help="Binary or hex firmware path")
    flash_p.add_argument("--confirm", action="store_true", help="Explicit user confirmation (REQ-0121)")

    # list-ebpf
    subparsers.add_parser("list-ebpf", help="List safe read-only eBPF tracing profiles")

    args = parser.parse_args()
    mgr = EmbeddedDebugManager()

    if args.command == "list-targets":
        print(json.dumps(mgr.list_targets(), indent=2))

    elif args.command == "openocd-cmd":
        print(json.dumps(mgr.generate_openocd_server_command(args.target), indent=2))

    elif args.command == "gdb-cmd":
        print(json.dumps(mgr.generate_gdb_attach_command(args.target, args.elf), indent=2))

    elif args.command == "qemu-cmd":
        print(json.dumps(mgr.generate_qemu_emulation_command(args.target), indent=2))

    elif args.command == "read-mem":
        print(json.dumps(mgr.inspect_memory_read_only(args.target, args.address), indent=2))

    elif args.command == "flash":
        try:
            res = mgr.flash_firmware(args.target, args.binary, confirmed=args.confirm)
            print(json.dumps(res, indent=2))
        except DebugSecurityViolationError as e:
            print(f"SICHERHEITSVERLETZUNG: {e}", file=sys.stderr)
            sys.exit(1)

    elif args.command == "list-ebpf":
        print(json.dumps(mgr.list_ebpf_profiles(), indent=2))


if __name__ == "__main__":
    main()

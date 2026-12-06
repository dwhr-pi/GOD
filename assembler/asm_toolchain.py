#!/usr/bin/env python3
"""SOURCE BUILD: GOD Assembler Edition Toolchain & POSIX Syscall Verification (REQ-0170 / IDEA-0002).

Provides the foundational toolchain verification, ELF64/AArch64/RISC-V assembler scaffolding,
and automated unit-test verification for the GOD Pure Assembler Edition.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

ASM_ROOT = Path(__file__).resolve().parent
REPO_ROOT = ASM_ROOT.parent

SUPPORTED_ARCHITECTURES = ("x86_64", "aarch64", "riscv64")

POSIX_SYSCALLS_X86_64 = {
    0: "sys_read",
    1: "sys_write",
    2: "sys_open",
    3: "sys_close",
    8: "sys_lseek",
    9: "sys_mmap",
    12: "sys_brk",
    39: "sys_getpid",
    56: "sys_clone",
    57: "sys_fork",
    59: "sys_execve",
    60: "sys_exit",
    231: "sys_exit_group",
    257: "sys_openat",
    435: "sys_clone3",
}


class AssemblerToolchainError(Exception):
    """Base exception for assembler toolchain operations."""


class AssemblerEditionManager:
    def __init__(self, asm_root=None):
        self.asm_root = Path(asm_root) if asm_root else ASM_ROOT
        self.asm_root.mkdir(parents=True, exist_ok=True)

    def check_toolchain_availability(self):
        """Checks which assembler and linker tools are installed on the host."""
        tools = {
            "nasm": shutil.which("nasm"),
            "fasm": shutil.which("fasm"),
            "as": shutil.which("as"),
            "ld": shutil.which("ld"),
            "riscv64-linux-gnu-as": shutil.which("riscv64-linux-gnu-as"),
            "qemu-system-x86_64": shutil.which("qemu-system-x86_64"),
            "qemu-system-aarch64": shutil.which("qemu-system-aarch64"),
            "qemu-system-riscv64": shutil.which("qemu-system-riscv64"),
        }
        available = [k for k, v in tools.items() if v is not None]
        return {
            "status": "READY" if available else "PLANNING_MODE",
            "available_tools": available,
            "tool_paths": {k: v for k, v in tools.items() if v is not None},
            "target_architectures": list(SUPPORTED_ARCHITECTURES),
        }

    def generate_syscall_table(self, arch="x86_64"):
        """Returns the normative POSIX syscall mapping table for the target architecture."""
        if arch not in SUPPORTED_ARCHITECTURES:
            raise AssemblerToolchainError(f"Architektur nicht unterstuetzt: {arch}")

        if arch == "x86_64":
            return {
                "architecture": arch,
                "calling_convention": "System V AMD64 ABI (RAX=Syscall-Nr, RDI, RSI, RDX, R10, R8, R9)",
                "instruction": "syscall",
                "syscalls": POSIX_SYSCALLS_X86_64,
            }
        elif arch == "aarch64":
            return {
                "architecture": arch,
                "calling_convention": "AAPCS64 (X8=Syscall-Nr, X0-X5=Argumente)",
                "instruction": "svc #0x0",
                "syscalls": {
                    63: "sys_read",
                    64: "sys_write",
                    56: "sys_openat",
                    57: "sys_close",
                    62: "sys_lseek",
                    215: "sys_mmap",
                    214: "sys_brk",
                    172: "sys_getpid",
                    220: "sys_clone",
                    221: "sys_execve",
                    93: "sys_exit",
                    94: "sys_exit_group",
                },
            }
        else:
            return {
                "architecture": arch,
                "calling_convention": "RISC-V Calling Convention (A7=Syscall-Nr, A0-A5=Argumente)",
                "instruction": "ecall",
                "syscalls": {
                    63: "sys_read",
                    64: "sys_write",
                    56: "sys_openat",
                    57: "sys_close",
                    62: "sys_lseek",
                    222: "sys_mmap",
                    214: "sys_brk",
                    172: "sys_getpid",
                    220: "sys_clone",
                    221: "sys_execve",
                    93: "sys_exit",
                    94: "sys_exit_group",
                },
            }

    def validate_asm_source(self, source_file):
        """Performs static validation of an assembler source file."""
        p = Path(source_file)
        if not p.is_file():
            raise AssemblerToolchainError(f"Assembler-Quelldatei nicht gefunden: {source_file}")

        content = p.read_text(encoding="utf-8")
        has_entry = ("global _start" in content) or ("_start:" in content)
        has_exit = ("60" in content or "93" in content) and ("syscall" in content or "svc" in content or "ecall" in content)

        return {
            "file": str(p),
            "lines_count": len(content.splitlines()),
            "has_entry_point": has_entry,
            "has_posix_exit": has_exit,
            "status": "PASS" if (has_entry and has_exit) else "WARN",
        }


def main():
    mgr = AssemblerEditionManager()
    print(json.dumps(mgr.check_toolchain_availability(), indent=2))


if __name__ == "__main__":
    main()